"""Deterministic, stateful itinerary planning logic for the Group 176 demo."""
from __future__ import annotations
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from catalogue import DEFAULT_DATA, load_attractions
from validators import PlannerError, validate_trip
from intent_handler import apply_chat_update
from scheduler import Scheduler

class ItineraryPlanner(Scheduler):
    def __init__(self, data_path=DEFAULT_DATA):
        try:
            super().__init__(load_attractions(data_path))
        except (ValueError, OSError) as exc:
            raise PlannerError(str(exc)) from exc

    validate_trip = staticmethod(validate_trip)
    apply_chat_update = staticmethod(apply_chat_update)

    def confirm_itinerary(self, itinerary: dict[str, Any], output_dir: str | Path = "output") -> Path:
        """Mock write action: persist the user-confirmed itinerary as a JSON booking record."""
        if not itinerary or not itinerary.get("attractions_scheduled"):
            raise PlannerError("Generate a feasible itinerary before confirming.")
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        record = dict(itinerary)
        record["status"] = "CONFIRMED_DEMO"
        record["confirmation_id"] = "TM-" + datetime.now().strftime("%Y%m%d%H%M%S")
        path = out / "confirmed_itinerary.json"
        path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        return path
