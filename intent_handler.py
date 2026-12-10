"""Deterministic, stateful itinerary planning logic for the Group 176 demo."""
from __future__ import annotations
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from validators import PlannerError
from catalogue import INTERESTS

def apply_chat_update(message: str, prefs: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Extract supported corrections from a free-text chat message."""
    updated = dict(prefs)
    changes: list[str] = []
    text = message.strip()
    low = text.lower()

    budget_match = re.search(r"(?:budget|spend|cost)[^\d-]{0,18}(?:₹|rs\.?|inr)?\s*(-?[\d,]+)", low)
    if budget_match:
        updated["budget"] = float(budget_match.group(1).replace(",", ""))
        changes.append(f"budget updated to ₹{updated['budget']:,.0f}")

    # Accept explicit ISO dates: 'dates 2026-12-10 to 2026-12-12'.
    date_match = re.search(r"(20\d{2}-\d{2}-\d{2})\s*(?:to|until|-)\s*(20\d{2}-\d{2}-\d{2})", low)
    if date_match:
        try:
            updated["start_date"] = date.fromisoformat(date_match.group(1))
            updated["end_date"] = date.fromisoformat(date_match.group(2))
            changes.append(f"travel dates updated to {updated['start_date']} through {updated['end_date']}")
        except ValueError:
            raise PlannerError("Invalid travel date.")

    # Duration is inclusive of the start date; explicit date ranges take precedence.
    duration_match = re.search(r"\b(\d+)\s*[- ]?\s*days?\b", low)
    if duration_match and not date_match:
        duration = int(duration_match.group(1))
        if not 1 <= duration <= 7:
            raise PlannerError("Trip duration must be between 1 and 7 days.")
        updated["end_date"] = updated["start_date"] + timedelta(days=duration - 1)
        changes.append(f"trip duration updated to {duration} day(s)")

    interest_terms = {i for i in INTERESTS if re.search(r"\b" + re.escape(i) + r"\b", low)}
    if interest_terms and any(word in low for word in ("interest", "prefer", "focus", "like", "instead", "change")):
        updated["interests"] = sorted(interest_terms)
        changes.append("interests updated to " + ", ".join(sorted(interest_terms)))

    people_match = re.search(r"(\d+)\s*(?:people|travellers|travelers|persons)", low)
    if people_match:
        updated["people"] = int(people_match.group(1))
        changes.append(f"traveller count updated to {updated['people']}")

    if any(word in low for word in ("all attractions", "all interests", "no preference")):
        updated["interests"] = []
        changes.append("interest filter cleared")

    return updated, changes


def is_confirmation(message):
    normalized = re.sub(r"[^a-z0-9\s]", "", message.lower()).strip()
    return normalized in {"confirm", "confirm itinerary", "confirm my itinerary", "yes confirm my itinerary", "yes confirm", "confirm booking", "yes proceed", "finalize my trip", "confirm my trip", "confirm this itinerary"}
