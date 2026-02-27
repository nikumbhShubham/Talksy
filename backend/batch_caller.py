# backend/batch_caller.py
"""
Batch calling module — reads a CSV of contacts and dials them one-by-one
using the Twilio API, respecting the 1 call-per-second rate limit.
Runs in a background thread so the API returns immediately.
"""
import csv
import io
import time
import uuid
import threading
from typing import Dict, List, Optional
from datetime import datetime
from twilio.rest import Client as TwilioClient
from call_logger import log_call_start


class BatchCaller:
    """Manages batch outbound calls from a CSV contact list."""

    def __init__(self, twilio_client: TwilioClient, from_number: str, voice_webhook_url: str, status_callback_url: str = None):
        self.twilio_client = twilio_client
        self.from_number = from_number
        self.voice_webhook_url = voice_webhook_url
        self.status_callback_url = status_callback_url
        # In-memory store for all batch jobs.  Key: batch_id
        self.batches: Dict[str, dict] = {}

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def start_batch(self, csv_content: str) -> dict:
        """
        Parse a CSV string and start calling contacts in a background thread.

        Expected CSV columns (header row required):
            phone   — E.164 phone number (e.g., +919876543210)
            name    — (optional) contact name

        Returns a summary dict with batch_id so the caller can poll status.
        """
        batch_id = uuid.uuid4().hex[:12]
        contacts = self._parse_csv(csv_content)

        if not contacts:
            return {"error": "No valid contacts found in CSV. Ensure a 'phone' column exists."}

        batch = {
            "batch_id": batch_id,
            "status": "running",
            "created_at": datetime.now().isoformat(),
            "total": len(contacts),
            "completed": 0,
            "failed": 0,
            "results": [],
            "contacts": contacts,
        }
        self.batches[batch_id] = batch

        # Fire-and-forget background thread
        thread = threading.Thread(
            target=self._run_batch,
            args=(batch_id,),
            daemon=True,
        )
        thread.start()

        return {
            "batch_id": batch_id,
            "status": "running",
            "total_contacts": len(contacts),
            "message": f"Batch started. {len(contacts)} contacts will be called sequentially.",
        }

    def get_status(self, batch_id: str) -> Optional[dict]:
        """Return current progress for a batch, or None if not found."""
        batch = self.batches.get(batch_id)
        if batch is None:
            return None
        return {
            "batch_id": batch["batch_id"],
            "status": batch["status"],
            "total": batch["total"],
            "completed": batch["completed"],
            "failed": batch["failed"],
            "results": batch["results"],
            "created_at": batch["created_at"],
        }

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _parse_csv(csv_content: str) -> List[dict]:
        """
        Parse CSV content into a list of contact dicts.
        Handles various column names and cleans phone numbers.
        """
        contacts = []
        reader = csv.DictReader(io.StringIO(csv_content))

        # Normalize header names (strip whitespace, lowercase)
        if reader.fieldnames is None:
            return contacts

        # Find the phone column (flexible naming)
        phone_col = None
        name_col = None
        headers = {h.strip().lower(): h for h in reader.fieldnames}
        for candidate in ("phone", "phone_number", "phonenumber", "number", "mobile", "tel"):
            if candidate in headers:
                phone_col = headers[candidate]
                break
        for candidate in ("name", "contact_name", "contactname", "full_name"):
            if candidate in headers:
                name_col = headers[candidate]
                break

        if phone_col is None:
            return contacts

        for row in reader:
            phone = (row.get(phone_col) or "").strip()
            if not phone:
                continue
            # Ensure E.164 format (starts with +)
            if not phone.startswith("+"):
                phone = "+" + phone
            contact = {"phone": phone}
            if name_col:
                contact["name"] = (row.get(name_col) or "").strip()
            contacts.append(contact)

        return contacts

    def _run_batch(self, batch_id: str):
        """Execute calls for a batch sequentially with 1-second delays."""
        batch = self.batches[batch_id]
        contacts = batch["contacts"]

        for i, contact in enumerate(contacts):
            phone = contact["phone"]
            name = contact.get("name", "Unknown")
            result = {
                "index": i + 1,
                "phone": phone,
                "name": name,
                "status": "pending",
                "call_sid": None,
                "error": None,
            }

            try:
                call_kwargs = dict(
                    to=phone,
                    from_=self.from_number,
                    url=self.voice_webhook_url,
                )
                if self.status_callback_url:
                    call_kwargs["status_callback"] = self.status_callback_url
                    call_kwargs["status_callback_event"] = ['completed', 'busy', 'no-answer', 'canceled', 'failed']
                call = self.twilio_client.calls.create(**call_kwargs)
                result["status"] = "initiated"
                result["call_sid"] = call.sid
                # Log to persistent call history
                log_call_start(call.sid, direction='outbound', to_number=phone, contact_name=name)
                print(f"BATCH [{batch_id}] Call {i+1}/{len(contacts)}: {phone} → SID {call.sid}")
            except Exception as e:
                result["status"] = "failed"
                result["error"] = str(e)
                batch["failed"] += 1
                print(f"BATCH [{batch_id}] Call {i+1}/{len(contacts)}: {phone} → FAILED: {e}")

            batch["results"].append(result)
            batch["completed"] += 1

            # Respect Twilio's 1 CPS rate limit (don't call faster than 1/sec)
            if i < len(contacts) - 1:
                time.sleep(1)

        batch["status"] = "completed"
        print(f"BATCH [{batch_id}] Completed. {batch['completed']} calls made, {batch['failed']} failed.")
