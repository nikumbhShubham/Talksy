# backend/tools.py
import json
import os
import uuid
from typing import Tuple, Optional
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email
from config import SENDGRID_API_KEY, DEFAULT_FROM_EMAIL, DEFAULT_REPLY_TO_EMAIL

# --- Tool Definitions ---

def schedule_consultation(date: str, time: str, client_name: str, business_type: str, email: Optional[str] = None) -> str:
    """
    Schedules a free marketing consultation for a potential client.
    """
    print(f"TOOL CALLED: schedule_consultation for {client_name} ({business_type}) on {date} at {time}")
    # In a real app, this would save to a calendar/CRM

    # Generate a demo meeting link
    token = uuid.uuid4().hex[:8]
    meeting_link = f"https://meet.smartconnect.ai/consult/{token}"

    # Optionally send confirmation email if possible
    email_status = None
    if email and SENDGRID_API_KEY:
        subject = "Your Consultation is Booked — Talksy"
        body_text = (
            f"Hi {client_name},\n\n"
            f"Your consultation is booked for {date} at {time}.\n"
            f"Business type: {business_type}\n\n"
            f"Join your meeting here: {meeting_link}\n\n"
            "If you need to reschedule, just reply to this email.\n\n"
            "Best regards,\nSmartConnect Team"
        )
        body_html = body_text.replace("\n", "<br>")
        try:
            msg = Mail(
                from_email=DEFAULT_FROM_EMAIL,
                to_emails=email,
                subject=subject,
                html_content=body_html
            )
            if DEFAULT_REPLY_TO_EMAIL:
                msg.reply_to = Email(DEFAULT_REPLY_TO_EMAIL)
            sg = SendGridAPIClient(SENDGRID_API_KEY)
            resp = sg.send(msg)
            email_status = "sent" if 200 <= resp.status_code < 300 else f"failed:{resp.status_code}"
        except Exception as e:
            error_detail = str(e)
            # Try to get more details from SendGrid error response
            if hasattr(e, 'body'):
                error_detail = f"{e} | Body: {e.body}"
            print(f"ERROR sending consultation email: {error_detail}")
            print(f"  From: {DEFAULT_FROM_EMAIL} → To: {email}")
            email_status = f"error:{error_detail}"

    return json.dumps({
        "status": "success",
        "message": f"Excellent. I've booked a consultation for {client_name} on {date} at {time}.",
        "meeting_link": meeting_link,
        "email_status": email_status,
        "email_to": email
    })

def send_marketing_brochure(email: str) -> str:
    """
    Emails the company's digital marketing brochure to a potential client.
    """
    print(f"TOOL CALLED: send_marketing_brochure to {email}")

    email_subject = "SmartConnect Marketing Brochure"
    email_body_text = (
        "Hi there,\n\n"
        "Thanks for your interest in our digital marketing services. "
        "Below is a link to view our latest brochure with an overview of packages, pricing, "
        "and a few quick success stories.\n\n"
        "Brochure: https://example.com/smartconnect-brochure\n\n"
        "If you'd like, I can also book a free consultation to discuss what fits best.\n\n"
        "Best regards,\n"
        "SmartConnect Team"
    )
    email_body_html = email_body_text.replace("\n", "<br>")

    # Validate configuration
    if not SENDGRID_API_KEY:
        print("ERROR: SENDGRID_API_KEY is not set. Cannot send email.")
        return json.dumps({
            "status": "error",
            "message": "Email service not configured. SENDGRID_API_KEY missing."
        })

    try:
        message = Mail(
            from_email=DEFAULT_FROM_EMAIL,
            to_emails=email,
            subject=email_subject,
            html_content=email_body_html
        )
        if DEFAULT_REPLY_TO_EMAIL:
            message.reply_to = Email(DEFAULT_REPLY_TO_EMAIL)
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print(f"SendGrid response status: {response.status_code}")
        if 200 <= response.status_code < 300:
            return json.dumps({
                "status": "success",
                "message": f"Great, I've sent our marketing brochure to {email}. It should arrive shortly.",
                "email_meta": {
                    "to": email,
                    "subject": email_subject
                }
            })
        else:
            return json.dumps({
                "status": "error",
                "message": f"Failed to send brochure to {email}. Please try again later.",
                "email_meta": {
                    "to": email,
                    "subject": email_subject
                }
            })
    except Exception as e:
        print(f"ERROR sending email via SendGrid: {e}")
        return json.dumps({
            "status": "error",
            "message": f"Error sending brochure to {email}: {str(e)}"
        })


# --- Tool Manifest ---
tools_manifest = [
    {
        "type": "function",
        "function": {
            "name": "schedule_consultation",
            "description": "Book a free, no-obligation marketing consultation with a marketing expert.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_name": {"type": "string", "description": "The name of the person or business."},
                    "business_type": {"type": "string", "description": "The type of business, e.g., 'cafe', 'plumbing', 'tech'."},
                    "date": {"type": "string", "description": "The desired date for the consultation, e.g., '2025-07-22'"},
                    "time": {"type": "string", "description": "The desired time for the consultation, e.g., '2:00 PM'"},
                    "email": {"type": "string", "description": "Optional. Confirmation email address to send meeting details."}
                },
                "required": ["client_name", "business_type", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_marketing_brochure",
            "description": "Sends an email containing the company's marketing brochure to the provided email address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {"type": "string", "description": "The client's email address."},
                },
                "required": ["email"],
            },
        },
    }
]

# --- Tool Executor ---
available_tools = {
    "schedule_consultation": schedule_consultation,
    "send_marketing_brochure": send_marketing_brochure,
}