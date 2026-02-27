# backend/app.py
import os
import json
import time
from fastapi import FastAPI, Request, Response, UploadFile, File
from fastapi.responses import PlainTextResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client as TwilioClient

from config import (
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER,
    NGROK_AUTH_TOKEN, NGROK_DOMAIN,
    GREETING_MESSAGE, SYSTEM_PROMPT, KNOWLEDGE_BASE_PATH,
)
from agent import Agent
from latency_tracker import get_tracker
from batch_caller import BatchCaller
from knowledge_base import KnowledgeBase
from call_logger import log_call_start, log_call_end, log_tool_used, get_call_history, get_call_stats

# --- Initialization ---
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
twilio_client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
latency_tracker = get_tracker()

# Shared knowledge base instance (used by all agents)
kb = KnowledgeBase()

# Runtime-configurable state
runtime_config = {
    "system_prompt": SYSTEM_PROMPT,
    "greeting_message": GREETING_MESSAGE,
}

# Store the ngrok public URL so outbound calls use it instead of localhost
ngrok_public_url = None

# Batch caller instance (created after app starts so the webhook URL is known)
batch_caller = None

# In-memory storage for active conversations.
# Key: Twilio CallSid, Value: dict with 'agent' and 'turn_data'
# Note: For production, use a more persistent store like Redis.
conversations = {}

# Store timing data for each call
# Key: CallSid, Value: dict with timing info
call_timing = {}


# --- Twilio Webhook Endpoint ---
@app.post("/voice", response_class=PlainTextResponse)
async def voice(request: Request):
    """
    This webhook handles the entire lifecycle of a phone call.
    It's called by Twilio when a call starts and after each <Gather>.
    """
    form_data = await request.form()
    call_sid = form_data.get('CallSid')
    current_time = time.time()
    twiml_response = VoiceResponse()

    # Initialize timing for new calls
    if call_sid not in call_timing:
        call_timing[call_sid] = {'turn_count': 0, 'gather_start_times': []}

    # Get or create an agent for this specific call
    if call_sid not in conversations:
        print(f"New call received: {call_sid}. Creating new agent.")
        # Use the runtime-configurable system prompt and shared KB
        conversations[call_sid] = {
            'agent': Agent(system_prompt=runtime_config["system_prompt"], knowledge_base=kb, call_sid=call_sid),
            'turn_count': 0,
        }
        # Log the call start (direction determined by who initiated)
        to_number = form_data.get('To') or form_data.get('Called') or ''
        direction = 'inbound' if form_data.get('Direction', '') == 'inbound' else 'outbound'
        log_call_start(call_sid, direction=direction, to_number=to_number)
        # Use configurable greeting
        twiml_response.say(
            runtime_config["greeting_message"],
            voice='Polly.Aditi', language='en-IN'
        )
    else:
        print(f"Continuing conversation for call: {call_sid}")
        conv_data = conversations[call_sid]
        agent = conv_data['agent']
        conv_data['turn_count'] += 1
        turn_id = conv_data['turn_count']

        user_input = form_data.get('SpeechResult', '').strip()

        # Calculate STT latency
        stt_latency_ms = None
        if user_input and call_timing[call_sid]['gather_start_times']:
            gather_start_time = call_timing[call_sid]['gather_start_times'].pop(0)
            stt_latency_ms = (current_time - gather_start_time) * 1000

        # Track end-to-end start time
        e2e_start_time = current_time

        if user_input:
            # Get the agent's response for this turn
            processing_start = time.time()
            ai_response = agent.run_conversation_turn(user_input)
            processing_end = time.time()
            processing_latency_ms = (processing_end - processing_start) * 1000

            # Estimate TTS latency based on response length
            response_length = len(ai_response)
            estimated_tts_latency_ms = (response_length / 5 / 2.5) * 1000

            # Calculate end-to-end latency
            e2e_end_time = time.time()
            end_to_end_latency_ms = (e2e_end_time - e2e_start_time) * 1000

            # Record the measurement
            latency_tracker.record_measurement(
                call_sid=call_sid,
                turn_id=turn_id,
                stt_latency_ms=stt_latency_ms,
                processing_latency_ms=processing_latency_ms,
                tts_latency_ms=estimated_tts_latency_ms,
                end_to_end_latency_ms=end_to_end_latency_ms,
                metadata={
                    'user_input_length': len(user_input),
                    'response_length': response_length
                }
            )

            print(f"Latency - STT: {stt_latency_ms:.2f}ms, Processing: {processing_latency_ms:.2f}ms, "
                  f"TTS (est): {estimated_tts_latency_ms:.2f}ms, E2E: {end_to_end_latency_ms:.2f}ms")

            twiml_response.say(ai_response, voice='Polly.Aditi', language='en-IN')
        else:
            twiml_response.say(
                "I didn't catch that. Could you please repeat your request?",
                voice='Polly.Aditi', language='en-IN'
            )

    # Always gather for the next user input
    gather_start_time = time.time()
    call_timing[call_sid]['gather_start_times'].append(gather_start_time)

    gather = Gather(input='speech', action=request.url_for('voice'), speech_timeout='auto', speech_model='phone_call')
    twiml_response.append(gather)

    # Fallback: if Gather times out (no speech detected), redirect back to /voice
    # instead of hanging up. This keeps the call alive.
    twiml_response.redirect(str(request.url_for('voice')))

    # Check call status to clean up finished calls
    call_status = form_data.get('CallStatus')
    if call_status in ['completed', 'failed', 'no-answer', 'canceled']:
        print(f"Call {call_sid} has ended with status: {call_status}. Cleaning up.")
        # Log call end with duration
        log_call_end(call_sid)
        if call_sid in conversations:
            del conversations[call_sid]
        if call_sid in call_timing:
            del call_timing[call_sid]
        return Response(content="", media_type="application/xml")

    return Response(content=str(twiml_response), media_type="application/xml")


# --- Endpoint to Initiate an Outgoing Call ---
@app.post("/make_call")
async def make_call(request: Request):
    """
    Initiates an outgoing call to a specified number.
    Accepts both JSON and form data.

    JSON body: {"to_number": "+1234567890"} or {"to": "+1234567890"}
    Form data: to_number=+1234567890 or to=+1234567890
    """
    try:
        to_number = None

        content_type = request.headers.get("content-type", "").lower()

        if "application/json" in content_type:
            body = await request.json()
            to_number = body.get('to_number') or body.get('to')
        else:
            form_data = await request.form()
            to_number = form_data.get('to_number') or form_data.get('to')

        if not to_number:
            return JSONResponse(
                content={
                    "error": "to_number is required",
                    "hint": "Send as JSON: {\"to_number\": \"+1234567890\"} or form data: to_number=+1234567890"
                },
                status_code=400
            )

        # Use ngrok public URL if available, otherwise fall back to request URL
        if ngrok_public_url:
            voice_webhook_url = f"{ngrok_public_url}/voice"
            status_callback_url = f"{ngrok_public_url}/call_status"
        else:
            voice_webhook_url = str(request.url_for('voice'))
            status_callback_url = str(request.url_for('call_status_webhook'))

        call = twilio_client.calls.create(
            to=to_number,
            from_=TWILIO_PHONE_NUMBER,
            url=voice_webhook_url,
            status_callback=status_callback_url,
            status_callback_event=['completed', 'busy', 'no-answer', 'canceled', 'failed'],
        )
        print(f"Call initiated: {call.sid}")
        # Log outbound call
        log_call_start(call.sid, direction='outbound', to_number=to_number)
        return {"message": f"Call initiated to {to_number}. Call SID: {call.sid}", "call_sid": call.sid, "status": "initiated"}
    except Exception as e:
        print(f"Error initiating call: {e}")
        return JSONResponse(content={"error": f"Error initiating call: {e}"}, status_code=500)


# --- Call Status Webhook (Twilio calls this when a call ends) ---
@app.post("/call_status", response_class=PlainTextResponse, name="call_status_webhook")
async def call_status_webhook(request: Request):
    """
    Twilio status callback — fires when a call transitions to a terminal state.
    This catches rejected, busy, no-answer, and failed calls that never reach /voice.
    """
    form_data = await request.form()
    call_sid = form_data.get('CallSid', '')
    call_status = form_data.get('CallStatus', '')
    duration = form_data.get('CallDuration')

    print(f"STATUS CALLBACK: {call_sid} → {call_status} (duration: {duration}s)")

    # Map Twilio statuses to our outcomes
    if call_status in ('completed',):
        log_call_end(call_sid, duration_seconds=int(duration) if duration else None)
    elif call_status in ('busy', 'no-answer', 'canceled', 'failed'):
        # These calls never connected — mark them with the right outcome
        from call_logger import _read_logs, _write_logs, _find_log, _lock
        with _lock:
            logs = _read_logs()
            log = _find_log(call_sid, logs)
            if log and log["outcome"] == "in-progress":
                log["outcome"] = call_status  # busy, no-answer, canceled, failed
                log["ended_at"] = __import__('datetime').datetime.now().isoformat()
                log["duration_seconds"] = int(duration) if duration else 0
                _write_logs(logs)
                print(f"LOGGED: Call {call_sid} ended with status '{call_status}'")

    return ""


# --- Batch Calling Endpoints ---
@app.post("/batch_call")
async def start_batch_call(request: Request, file: UploadFile = File(None)):
    """
    Start a batch calling campaign from a CSV file.

    CSV must have a 'phone' column (required) and optional 'name' column.
    Accepts either:
      - A file upload (multipart form with 'file' field)
      - Raw CSV text in the JSON body: {"csv_content": "phone,name\\n+1234567890,John"}
    """
    global batch_caller
    # Use ngrok public URL if available, otherwise fall back to request URL
    if ngrok_public_url:
        voice_webhook_url = f"{ngrok_public_url}/voice"
    else:
        voice_webhook_url = str(request.url_for('voice'))

    # Initialize batch caller if needed
    status_cb = f"{ngrok_public_url}/call_status" if ngrok_public_url else str(request.url_for('call_status_webhook'))
    if batch_caller is None:
        batch_caller = BatchCaller(twilio_client, TWILIO_PHONE_NUMBER, voice_webhook_url, status_callback_url=status_cb)
    else:
        # Update URLs in case they changed
        batch_caller.voice_webhook_url = voice_webhook_url
        batch_caller.status_callback_url = status_cb

    try:
        csv_content = None

        if file and file.filename:
            # File upload
            raw = await file.read()
            csv_content = raw.decode("utf-8")
        else:
            # JSON body
            content_type = request.headers.get("content-type", "").lower()
            if "application/json" in content_type:
                body = await request.json()
                csv_content = body.get("csv_content")

        if not csv_content:
            return JSONResponse(
                content={
                    "error": "No CSV data provided",
                    "hint": "Upload a CSV file or send JSON: {\"csv_content\": \"phone,name\\n+1234567890,John\"}"
                },
                status_code=400
            )

        result = batch_caller.start_batch(csv_content)
        if "error" in result:
            return JSONResponse(content=result, status_code=400)
        return result

    except Exception as e:
        print(f"Error starting batch call: {e}")
        return JSONResponse(content={"error": f"Error starting batch: {e}"}, status_code=500)


@app.get("/batch_status/{batch_id}")
async def get_batch_status(batch_id: str):
    """Get the status and progress of a batch calling campaign."""
    if batch_caller is None:
        return JSONResponse(content={"error": "No batch calls have been started"}, status_code=404)

    status = batch_caller.get_status(batch_id)
    if status is None:
        return JSONResponse(content={"error": f"Batch '{batch_id}' not found"}, status_code=404)
    return status


# --- Call History & Stats Endpoints ---
@app.get("/calls/history")
async def call_history(limit: int = 50, outcome: str = "all", search: str = ""):
    """Return call history with optional filters."""
    return get_call_history(limit=limit, outcome_filter=outcome, search=search or None)


@app.get("/calls/stats")
async def call_stats():
    """Return aggregated call statistics for the dashboard."""
    return get_call_stats()


# --- Runtime Configuration Endpoints ---
@app.get("/config/current")
async def get_current_config():
    """Return current runtime configuration."""
    return {
        "system_prompt": runtime_config["system_prompt"],
        "greeting_message": runtime_config["greeting_message"],
        "knowledge_base_loaded": kb.retriever is not None,
        "twilio_phone": TWILIO_PHONE_NUMBER,
    }


@app.post("/config/prompt")
async def update_prompt(request: Request):
    """
    Update the system prompt at runtime. New calls will use the updated prompt.
    Existing active calls are NOT affected.

    JSON body: {"system_prompt": "...", "greeting_message": "..."}
    Both fields are optional — only provided fields are updated.
    """
    try:
        body = await request.json()
        updated = []

        if "system_prompt" in body and body["system_prompt"].strip():
            runtime_config["system_prompt"] = body["system_prompt"].strip()
            updated.append("system_prompt")

        if "greeting_message" in body and body["greeting_message"].strip():
            runtime_config["greeting_message"] = body["greeting_message"].strip()
            updated.append("greeting_message")

        if not updated:
            return JSONResponse(
                content={"error": "No valid fields provided. Send 'system_prompt' and/or 'greeting_message'."},
                status_code=400
            )

        return {"message": f"Updated: {', '.join(updated)}. New calls will use the updated configuration."}
    except Exception as e:
        return JSONResponse(content={"error": f"Failed to update config: {e}"}, status_code=500)


@app.post("/config/knowledge-base")
async def update_knowledge_base(file: UploadFile = File(...)):
    """
    Upload a new knowledge base file (TXT) to rebuild the FAISS vector store.
    The new KB takes effect immediately for all new conversation turns.
    """
    try:
        if not file.filename:
            return JSONResponse(content={"error": "No file provided"}, status_code=400)

        # Save the uploaded file to the knowledge_base_data directory
        kb_dir = os.path.join(os.path.dirname(__file__), "knowledge_base_data")
        os.makedirs(kb_dir, exist_ok=True)
        save_path = os.path.join(kb_dir, file.filename)

        content = await file.read()
        with open(save_path, "wb") as f:
            f.write(content)

        # Rebuild the vector store from the new file
        kb.rebuild(save_path)

        return {
            "message": f"Knowledge base rebuilt from '{file.filename}'.",
            "file_size_bytes": len(content),
        }
    except Exception as e:
        print(f"Error rebuilding knowledge base: {e}")
        return JSONResponse(content={"error": f"Failed to rebuild knowledge base: {e}"}, status_code=500)


# --- ngrok Automation ---
def setup_ngrok(port: int):
    """
    Start an ngrok tunnel and auto-update the Twilio phone number's webhook URL.
    This eliminates the need to manually copy/paste ngrok URLs into the Twilio console.

    Requires NGROK_AUTH_TOKEN in .env. Optionally set NGROK_DOMAIN for a static URL.
    """
    if not NGROK_AUTH_TOKEN:
        print("ℹ️  NGROK_AUTH_TOKEN not set — skipping ngrok auto-setup.")
        print("   To enable: add NGROK_AUTH_TOKEN to your .env file.")
        return None

    try:
        from pyngrok import ngrok, conf

        # Configure pyngrok
        conf.get_default().auth_token = NGROK_AUTH_TOKEN

        # Start tunnel (with static domain if configured)
        if NGROK_DOMAIN:
            tunnel = ngrok.connect(port, domain=NGROK_DOMAIN)
        else:
            tunnel = ngrok.connect(port)

        public_url = tunnel.public_url
        # Ensure HTTPS
        if public_url.startswith("http://"):
            public_url = public_url.replace("http://", "https://", 1)

        print(f"🌐 ngrok tunnel active: {public_url}")

        # Store globally so outbound calls use this URL
        global ngrok_public_url
        ngrok_public_url = public_url

        # Auto-update Twilio phone number webhook
        try:
            numbers = twilio_client.incoming_phone_numbers.list(
                phone_number=TWILIO_PHONE_NUMBER
            )
            if numbers:
                phone_sid = numbers[0].sid
                twilio_client.incoming_phone_numbers(phone_sid).update(
                    voice_url=f"{public_url}/voice",
                    voice_method="POST"
                )
                print(f"✅ Twilio webhook auto-updated to: {public_url}/voice")
            else:
                print(f"⚠️  Could not find phone number {TWILIO_PHONE_NUMBER} in your Twilio account.")
                print(f"   Please manually set the webhook URL to: {public_url}/voice")
        except Exception as e:
            print(f"⚠️  Could not auto-update Twilio webhook: {e}")
            print(f"   Please manually set the webhook URL to: {public_url}/voice")

        return public_url

    except ImportError:
        print("⚠️  pyngrok is not installed. Install it: pip install pyngrok")
        return None
    except Exception as e:
        print(f"⚠️  ngrok setup failed: {e}")
        return None


# --- Main execution (using Uvicorn) ---
if __name__ == "__main__":
    import uvicorn

    # Make sure the knowledge base exists before starting the server
    from create_kb import create_vector_store
    create_vector_store()

    PORT = 5000

    # Auto-setup ngrok tunnel + update Twilio webhook
    setup_ngrok(PORT)

    uvicorn.run(app, host="0.0.0.0", port=PORT)