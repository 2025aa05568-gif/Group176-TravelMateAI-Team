"""Deterministic, stateful itinerary planning logic for the Group 176 demo."""
from __future__ import annotations
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from catalogue import INTERESTS

class PlannerError(ValueError):
    pass

def validate_trip(start: date, end: date, budget: float, people: int) -> None:
    if end < start:
        raise PlannerError("The end date must be on or after the start date.")
    if (end - start).days > 6:
        raise PlannerError("For this Phase I demo, a trip can be at most 7 days.")
    if not __import__("math").isfinite(budget) or budget <= 0:
        raise PlannerError("Budget must be greater than zero.")
    if people < 1 or people > 10:
        raise PlannerError("Travellers must be between 1 and 10.")

