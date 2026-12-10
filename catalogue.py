"""Deterministic, stateful itinerary planning logic for the Group 176 demo."""
from __future__ import annotations
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

DEFAULT_DATA = Path(__file__).parent / "data" / "attractions.json"
INTERESTS = {"nature", "history", "science", "culture", "wildlife", "adventure", "shopping", "art", "food"}


def load_attractions(data_path=DEFAULT_DATA):
        data_path = Path(data_path)
        if not data_path.exists():
            raise FileNotFoundError(f"Attraction dataset not found: {data_path}")
        with data_path.open(encoding="utf-8") as f:
            rows = json.load(f)
        if not isinstance(rows, list) or not rows:
            raise ValueError("The attraction dataset must be a non-empty JSON list.")
        for row in rows:
            for key in ("id", "name", "category", "open", "close", "visit_hours", "ticket_per_person"):
                if key not in row:
                    raise ValueError(f"Attraction record is missing '{key}'.")
            datetime.strptime(row["open"], "%H:%M")
            datetime.strptime(row["close"], "%H:%M")
        return rows

