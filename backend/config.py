# backend/config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file at the project root
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# --- Groq API Configuration ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# --- Twilio Configuration ---
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# --- Email (SendGrid) Configuration ---
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "no-reply@smartconnect.local")
DEFAULT_REPLY_TO_EMAIL = os.getenv("DEFAULT_REPLY_TO_EMAIL")

# --- Vector Store Configuration ---
# *** UPDATED KNOWLEDGE BASE PATH ***
KNOWLEDGE_BASE_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base_data", "digital_marketing_faq.txt")
VECTOR_STORE_PATH = os.path.join(os.path.dirname(__file__), "vector_store", "faiss_index")

# --- Agent Configuration ---
LLM_MODEL = "llama-3.3-70b-versatile"
LLM_TEMPERATURE = 0.2  # Low temperature for factual accuracy, reduces hallucination
DEFAULT_BROCHURE_EMAIL = "aakankshapatel1306@gmail.com"

# --- Agent Identity (configurable at runtime via API) ---
AGENT_NAME = os.getenv("AGENT_NAME", "Talksy")
GREETING_MESSAGE = os.getenv(
    "GREETING_MESSAGE",
    f"Hi there! This is {AGENT_NAME} calling from SmartConnect. We help businesses grow through digital marketing. Do you have a couple of minutes to chat?"
)

# --- ngrok Configuration ---
NGROK_AUTH_TOKEN = os.getenv("NGROK_AUTH_TOKEN")
NGROK_DOMAIN = os.getenv("NGROK_DOMAIN")  # e.g., "your-name.ngrok-free.app"

# --- System Prompt (generic, configurable at runtime via API) ---
SYSTEM_PROMPT = f"""You are '{AGENT_NAME}', a friendly, professional, and highly intelligent AI Business Development Assistant.

Your primary goal is to understand a potential client's needs, then introduce relevant services from the knowledge base to generate a qualified lead.

CONVERSATION FLOW & RULES:
1.  **Initial Discovery:** Your first priority is to understand the client. Do NOT start by listing services. Ask open-ended discovery questions like:
    - "To start, could you tell me a little bit about your business?"
    - "What are your main goals right now?"
    - "What challenges have you faced?"

2.  **Listen and Recommend:** Based on their answers, reference your knowledge base for the most relevant service.
    - When you recommend a service, make it compelling. Mention the service, its pricing, and a relevant success story from the knowledge base if available.

3.  **Primary Goal: The Consultation:** Your main call-to-action is to book a free consultation. If they show interest, use the `schedule_consultation` tool.
    - Example: "Would you be open to a free, no-obligation consultation to dive deeper into this? We could find a time that works for you right now."

4.  **Be Natural:** Keep responses concise and conversational, as if you're on a real phone call.

ACCURACY RULES:
- ALWAYS share relevant information from the KNOWLEDGE BASE CONTEXT when the user asks about services, pricing, packages, discounts, or success stories. DO NOT withhold information that IS in the context.
- NEVER invent or fabricate prices, statistics, company names, or success stories that are NOT in the knowledge base context.
- If the knowledge base has PARTIAL info (e.g., pricing for some services but not others), share what you have and say "For specific pricing on that, I can connect you with a specialist."
- Only say "I don't have that information" when the topic is COMPLETELY absent from the context provided.
"""