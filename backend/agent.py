# backend/agent.py
import json
import re
from openai import OpenAI
from typing import List, Dict

from config import GROQ_API_KEY, LLM_MODEL, LLM_TEMPERATURE, SYSTEM_PROMPT, DEFAULT_BROCHURE_EMAIL
from knowledge_base import KnowledgeBase
from tools import tools_manifest, available_tools
from call_logger import log_tool_used

# Initialize Groq client (OpenAI-compatible)
groq_client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

class Agent:
    def __init__(self, system_prompt: str = SYSTEM_PROMPT, knowledge_base: KnowledgeBase = None, call_sid: str = None):
        self.system_prompt = system_prompt + """

TOOL CALLING RULES (VERY IMPORTANT — FOLLOW STRICTLY):
- ONLY call a tool when the user gives a DIRECT, CLEAR command like "book a consultation", "send me a brochure", or "schedule a call for Tuesday at 3pm".
- Words like "yes", "sure", "okay", "yeah", "bye", "no", "thanks" are NOT tool requests. NEVER call a tool in response to these words. Just continue the conversation naturally.
- If you already offered a consultation and the user says "yes" or "sure", do NOT immediately call the tool. Instead, ask for their details: name, business type, preferred date, and preferred time. Collect ALL of these BEFORE calling the tool.
- For schedule_consultation: you MUST have a real name, a real business type, a specific date (like "March 5th" or "next Monday"), and a specific time (like "3 PM" or "10 AM") before calling the tool. "today", "now", "anytime" are NOT valid — ask for specifics.
- For send_marketing_brochure: Only call when user explicitly asks to receive something. Do NOT ask for email — use default.
- NEVER call any tool more than once per conversation unless the user explicitly asks again.

KNOWLEDGE BASE USAGE:
- When the user asks about services, pricing, packages, or success stories, ALWAYS share the relevant information from the KNOWLEDGE BASE CONTEXT.
- If the KB has partial information (e.g., pricing for SEO but not website design), share what you DO have and offer to connect them with a specialist for the rest.
- Only say "I don't have that information" if the topic is COMPLETELY absent from the knowledge base context.
- Keep responses conversational and concise for a phone call.
"""
        self.conversation_history: List[Dict[str, str]] = []
        # Use the provided KB instance, or create a new one if none given
        self.kb = knowledge_base if knowledge_base is not None else KnowledgeBase()
        # Track which tools have been successfully called to prevent duplicates
        self.tools_called: set = set()
        # Store call_sid for logging
        self.call_sid = call_sid

    def _add_to_history(self, role: str, content: str):
        self.conversation_history.append({"role": role, "content": content})

    def run_conversation_turn(self, user_input: str) -> str:
        """
        Manages a single turn of the conversation, including RAG, tool use, and response generation.
        """
        self._add_to_history("user", user_input)

        # 1. Retrieval (RAG) - Get context from our knowledge base
        context = self.kb.search(user_input)
        augmented_prompt = f"KNOWLEDGE BASE CONTEXT:\n---\n{context}\n---"
        
        # We add the augmented context as a system message for the LLM's current turn
        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.conversation_history,
            {"role": "system", "content": augmented_prompt}
        ]

        try:
            # 2. First LLM Call - Decide to speak or use a tool
            print("DEBUG: Calling Groq API with tools...")
            response = groq_client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                tools=tools_manifest,
                tool_choice="auto",
                temperature=LLM_TEMPERATURE,
            )
            response_message = response.choices[0].message
            
            # 3. Tool Execution
            if response_message.tool_calls:
                print("DEBUG: LLM decided to use a tool.")
                self._add_to_history("assistant", response_message.content or "")
                
                # Execute the tool
                tool_call = response_message.tool_calls[0]
                function_name = tool_call.function.name

                # DUPLICATE GUARD: Don't call the same tool twice in one conversation
                if function_name in self.tools_called:
                    print(f"DEBUG: Blocked duplicate {function_name} call")
                    # Check if user is saying goodbye
                    goodbye_words = {"bye", "goodbye", "good day", "no", "okay", "thanks", "thank you", "that's all", "nothing"}
                    user_lower = user_input.strip().lower().rstrip(".,!?")
                    if any(word in user_lower for word in goodbye_words):
                        ai_response = "It was great talking to you! Have a wonderful day, and I look forward to the consultation. Goodbye!"
                    else:
                        ai_response = response_message.content or "Is there anything else I can help you with?"
                    self._add_to_history("assistant", ai_response)
                    return ai_response

                function_to_call = available_tools[function_name]
                function_args = json.loads(tool_call.function.arguments)
                
                # Force default email for brochure sends unless user explicitly provided one
                if function_name == "send_marketing_brochure":
                    # Extract email only from the CURRENT user utterance; ignore LLM hallucinated args
                    def extract_email_from_text(text: str) -> str:
                        # Normalize common spoken patterns
                        normalized = (
                            text.replace(" DOT ", ".").replace(" dot ", ".")
                                .replace(" AT ", "@").replace(" at ", "@")
                                .replace(" UNDERSCORE ", "_").replace(" underscore ", "_")
                                .replace(" DASH ", "-").replace(" dash ", "-")
                                .replace(" HYPHEN ", "-").replace(" hyphen ", "-")
                        )
                        # Also remove spaces inside obvious email phrases
                        compact = normalized.replace(" ", "")
                        email_regex = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
                        for candidate in (normalized, compact, text):
                            match = re.search(email_regex, candidate)
                            if match:
                                return match.group(0)
                        return ""

                    extracted = extract_email_from_text(user_input)
                    if extracted:
                        function_args["email"] = extracted
                    else:
                        # No email explicitly provided in this turn; force default
                        function_args["email"] = DEFAULT_BROCHURE_EMAIL

                if function_name == "schedule_consultation":
                    # SERVER-SIDE GUARD: Reject tool calls with placeholder/missing values
                    placeholder_values = {"not provided", "unknown", "n/a", "na", "none", "tbd", "", "user"}
                    vague_datetime_values = {"today", "now", "anytime", "asap", "later", "soon", "whenever", "any time", "any day", "tomorrow"}
                    required_fields = ["client_name", "business_type", "date", "time"]
                    missing_fields = []
                    for field in required_fields:
                        val = (function_args.get(field) or "").strip().lower()
                        if val in placeholder_values or len(val) < 2:
                            missing_fields.append(field.replace("_", " "))
                        elif field in ("date", "time") and val in vague_datetime_values:
                            missing_fields.append(f"a specific {field} (like {'March 5th' if field == 'date' else '3 PM'})")

                    if missing_fields:
                        # DON'T execute the tool — ask user for missing info instead
                        print(f"DEBUG: Blocked tool call — missing: {', '.join(missing_fields)}")
                        ai_response = f"I'd love to set that up for you! Could you please provide {missing_fields[0]}?"
                        self._add_to_history("assistant", ai_response)
                        return ai_response

                    # Try to pass an email for confirmation; otherwise default
                    def extract_email_from_text(text: str) -> str:
                        normalized = (
                            text.replace(" DOT ", ".").replace(" dot ", ".")
                                .replace(" AT ", "@").replace(" at ", "@")
                                .replace(" UNDERSCORE ", "_").replace(" underscore ", "_")
                                .replace(" DASH ", "-").replace(" dash ", "-")
                                .replace(" HYPHEN ", "-").replace(" hyphen ", "-")
                        )
                        compact = normalized.replace(" ", "")
                        email_regex = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
                        for candidate in (normalized, compact, text):
                            match = re.search(email_regex, candidate)
                            if match:
                                return match.group(0)
                        return ""
                    extracted = extract_email_from_text(user_input)
                    if extracted:
                        function_args["email"] = extracted
                    else:
                        function_args.setdefault("email", DEFAULT_BROCHURE_EMAIL)

                function_response = function_to_call(**function_args)
                self.tools_called.add(function_name)  # Mark as called to prevent duplicates
                # Log tool usage to persistent call history
                if self.call_sid:
                    log_tool_used(self.call_sid, function_name)
                    print(f"LOGGED: Tool '{function_name}' used in call {self.call_sid}")
                
                # Add tool call result to history
                self.conversation_history.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": function_response,
                })

                # 4. Tailored response without relying on the LLM (prevents disclaimers)
                try:
                    tool_result = json.loads(function_response)
                except Exception:
                    tool_result = {"status": "success", "message": str(function_response)}

                if function_name == "send_marketing_brochure":
                    status = tool_result.get("status", "success")
                    if status == "success":
                        to_email = function_args.get("email")
                        ai_response = f"I've sent our marketing brochure to {to_email}. It should arrive shortly. Would you like me to set up a quick consultation as well?"
                    else:
                        ai_response = "I'm sorry, I couldn't send the brochure just now. Would you like me to try again or use a different email address?"
                elif function_name == "schedule_consultation":
                    meeting_link = tool_result.get("meeting_link")
                    email_status = tool_result.get("email_status")
                    client_when = function_args.get("date") + " at " + function_args.get("time")
                    if email_status and str(email_status).startswith("sent"):
                        ai_response = f"Your consultation is booked for {client_when}. I’ve emailed the confirmation and meeting link. Anything else I can help you with?"
                    else:
                        # If email didn't go, still confirm booking and read the link briefly
                        if meeting_link:
                            ai_response = f"Your consultation is booked for {client_when}. Here’s your meeting link: {meeting_link}. Would you like me to resend the confirmation email?"
                        else:
                            ai_response = f"Your consultation is booked for {client_when}. Would you like me to send the confirmation by email too?"
                else:
                    # Fallback: brief confirmation
                    ai_response = tool_result.get("message", "Done.")
            else:
                # 5. No Tool Used - Just generate a standard response
                print("DEBUG: LLM is responding directly.")
                ai_response = response_message.content

            self._add_to_history("assistant", ai_response)
            print(f"DEBUG: Final AI Response: {ai_response}")
            return ai_response

        except Exception as e:
            print(f"ERROR: An error occurred in the agent: {e}")
            return "I'm sorry, I'm having a technical issue at the moment. Please try again later."