# backend/call_logger.py
"""
Persistent call history logger using a local JSON file.
Logs call events (start, tool usage, end) and provides query methods.
"""

import json
import os
import threading
from datetime import datetime
from typing import List, Optional, Dict

CALL_LOG_PATH = os.path.join(os.path.dirname(__file__), "call_history.json")
_lock = threading.Lock()


def _read_logs() -> List[Dict]:
    """Read all call logs from the JSON file."""
    if not os.path.exists(CALL_LOG_PATH):
        return []
    try:
        with open(CALL_LOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _write_logs(logs: List[Dict]):
    """Write all call logs to the JSON file."""
    with open(CALL_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2, default=str)


def _find_log(call_sid: str, logs: List[Dict]) -> Optional[Dict]:
    """Find a call log entry by CallSid."""
    for log in logs:
        if log.get("call_sid") == call_sid:
            return log
    return None


def log_call_start(call_sid: str, direction: str = "outbound", to_number: str = "", contact_name: str = ""):
    """Log when a new call starts."""
    with _lock:
        logs = _read_logs()
        # Don't duplicate
        if _find_log(call_sid, logs):
            return
        logs.append({
            "call_sid": call_sid,
            "direction": direction,
            "to_number": to_number,
            "contact_name": contact_name,
            "started_at": datetime.now().isoformat(),
            "ended_at": None,
            "duration_seconds": None,
            "outcome": "in-progress",  # in-progress → completed/no-answer
            "tools_used": [],          # ["schedule_consultation", "send_marketing_brochure"]
            "consultation_booked": False,
            "brochure_sent": False,
        })
        _write_logs(logs)


def log_tool_used(call_sid: str, tool_name: str):
    """Log when the agent uses a tool during a call."""
    with _lock:
        logs = _read_logs()
        log = _find_log(call_sid, logs)
        if not log:
            return
        if tool_name not in log["tools_used"]:
            log["tools_used"].append(tool_name)
        if tool_name == "schedule_consultation":
            log["consultation_booked"] = True
            log["outcome"] = "booked"
        elif tool_name == "send_marketing_brochure":
            log["brochure_sent"] = True
        _write_logs(logs)


def log_call_end(call_sid: str, duration_seconds: Optional[int] = None):
    """Log when a call ends."""
    with _lock:
        logs = _read_logs()
        log = _find_log(call_sid, logs)
        if not log:
            return
        log["ended_at"] = datetime.now().isoformat()
        if duration_seconds is not None:
            log["duration_seconds"] = duration_seconds
        elif log["started_at"]:
            # Calculate duration from start time
            try:
                start = datetime.fromisoformat(log["started_at"])
                log["duration_seconds"] = int((datetime.now() - start).total_seconds())
            except (ValueError, TypeError):
                pass
        # If no tool was used and call completed, mark as "completed" (chatted but didn't book)
        if log["outcome"] == "in-progress":
            log["outcome"] = "completed"
        _write_logs(logs)


def get_call_history(
    limit: int = 50,
    outcome_filter: Optional[str] = None,
    search: Optional[str] = None,
) -> List[Dict]:
    """
    Get call history with optional filters.
    Returns most recent calls first.
    """
    logs = _read_logs()

    # Filter by outcome
    if outcome_filter and outcome_filter != "all":
        logs = [l for l in logs if l.get("outcome") == outcome_filter]

    # Search by contact name or phone number
    if search:
        search_lower = search.lower()
        logs = [
            l for l in logs
            if search_lower in (l.get("contact_name") or "").lower()
            or search_lower in (l.get("to_number") or "").lower()
        ]

    # Sort by most recent first
    logs.sort(key=lambda x: x.get("started_at", ""), reverse=True)

    return logs[:limit]


def get_call_stats() -> Dict:
    """
    Calculate aggregated statistics from call history.
    Returns total calls, avg duration, booking rate, and daily call counts.
    """
    logs = _read_logs()

    if not logs:
        return {
            "total_calls": 0,
            "avg_duration_seconds": 0,
            "avg_duration_display": "0:00",
            "booking_rate": 0,
            "bookings_count": 0,
            "completed_calls": 0,
            "daily_calls": [],
            "recent_activity": [],
        }

    total = len(logs)
    completed = [l for l in logs if l.get("outcome") != "in-progress"]
    bookings = [l for l in logs if l.get("consultation_booked")]

    # Average duration (only for calls that have duration)
    durations = [l["duration_seconds"] for l in logs if l.get("duration_seconds")]
    avg_dur = int(sum(durations) / len(durations)) if durations else 0
    avg_min = avg_dur // 60
    avg_sec = avg_dur % 60

    # Booking rate
    booking_rate = round((len(bookings) / len(completed) * 100), 1) if completed else 0

    # Daily call counts (last 7 days)
    daily = {}
    for log in logs:
        if log.get("started_at"):
            try:
                day = datetime.fromisoformat(log["started_at"]).strftime("%Y-%m-%d")
                daily[day] = daily.get(day, 0) + 1
            except (ValueError, TypeError):
                pass

    # Sort daily by date and take last 7
    daily_sorted = sorted(daily.items(), key=lambda x: x[0])[-7:]
    daily_calls = [{"date": d, "calls": c} for d, c in daily_sorted]

    # Recent activity (last 5 calls)
    recent = sorted(logs, key=lambda x: x.get("started_at", ""), reverse=True)[:5]
    recent_activity = []
    for r in recent:
        started = r.get("started_at", "")
        try:
            time_ago = _time_ago(datetime.fromisoformat(started))
        except (ValueError, TypeError):
            time_ago = "unknown"

        recent_activity.append({
            "contact": r.get("contact_name") or r.get("to_number", "Unknown"),
            "phone": r.get("to_number", ""),
            "outcome": r.get("outcome", "unknown"),
            "time_ago": time_ago,
        })

    return {
        "total_calls": total,
        "avg_duration_seconds": avg_dur,
        "avg_duration_display": f"{avg_min}:{avg_sec:02d}",
        "booking_rate": booking_rate,
        "bookings_count": len(bookings),
        "completed_calls": len(completed),
        "daily_calls": daily_calls,
        "recent_activity": recent_activity,
    }


def _time_ago(dt: datetime) -> str:
    """Convert a datetime to a human-readable 'X ago' string."""
    diff = datetime.now() - dt
    seconds = int(diff.total_seconds())
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        mins = seconds // 60
        return f"{mins} min ago"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}h ago"
    else:
        days = seconds // 86400
        return f"{days}d ago"
