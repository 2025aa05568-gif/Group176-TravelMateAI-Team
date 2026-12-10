"""Deterministic, stateful itinerary planning logic for the Group 176 demo."""
from __future__ import annotations
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from catalogue import INTERESTS
from validators import PlannerError, validate_trip

class Scheduler:
    def build_itinerary(self, start: date, end: date, budget: float,
                        interests: list[str] | None = None, people: int = 1) -> dict[str, Any]:
        validate_trip(start, end, budget, people)
        chosen = {x.lower() for x in (interests or []) if x.lower() in INTERESTS}
        candidates = [a for a in self.attractions if not chosen or a["category"] in chosen]
        if not candidates:
            raise PlannerError("No attractions match those interests. Try another interest.")
        days_count = (end - start).days + 1
        # Spread the attractions across days, prioritising category matches and lower ticket cost.
        candidates.sort(key=lambda a: (a["ticket_per_person"], a["name"]))
        # Rotate the list so a multi-day trip does not repeat attractions.
        daily_fixed_cost = 300 * people + 350 * people  # local transport + meals estimate
        remaining = float(budget)
        days = []
        cursor = 0
        for day_index in range(days_count):
            current_date = start + timedelta(days=day_index)
            current_time = 9 * 60
            items = []
            day_ticket_total = 0
            while len(items) < 3 and cursor < len(candidates):
                attraction = candidates[cursor]
                cursor += 1
                open_min = self._minutes(attraction["open"])
                close_min = self._minutes(attraction["close"])
                duration = int(float(attraction["visit_hours"]) * 60)
                start_min = max(current_time, open_min)
                end_min = start_min + duration
                ticket_total = int(attraction["ticket_per_person"]) * people
                # Leave a 30-minute travel buffer between visits and preserve opening hours.
                if end_min > close_min or start_min >= close_min:
                    continue
                if daily_fixed_cost + day_ticket_total + ticket_total > remaining:
                    continue
                items.append({
                    "id": attraction["id"], "name": attraction["name"],
                    "category": attraction["category"], "area": attraction.get("area", ""),
                    "start": self._clock(start_min), "end": self._clock(end_min),
                    "open": attraction["open"], "close": attraction["close"],
                    "ticket_cost": ticket_total, "description": attraction.get("description", "")
                })
                day_ticket_total += ticket_total
                current_time = end_min + 30
            day_cost = (daily_fixed_cost + day_ticket_total) if items else 0
            remaining -= day_cost
            days.append({
                "date": current_date.isoformat(), "attractions": items,
                "estimated_cost": day_cost,
                "note": "Includes estimated meals and local transport; attraction tickets are based on the synthetic catalogue."
            })
        total = sum(d["estimated_cost"] for d in days)
        scheduled = sum(len(d["attractions"]) for d in days)
        return {
            "destination": "Bengaluru, India", "start_date": start.isoformat(),
            "end_date": end.isoformat(), "budget": float(budget), "travellers": people,
            "interests": sorted(chosen) if chosen else ["all"],
            "days": days, "estimated_total": total, "remaining_budget": float(budget) - total,
            "attractions_scheduled": scheduled,
            "warnings": (["Some days have fewer than three attractions because of opening hours, budget, or catalogue limits."]
                         if any(len(d["attractions"]) < 3 for d in days) else [])
        }

    @staticmethod
    def _minutes(value: str) -> int:
        h, m = map(int, value.split(":"))
        return h * 60 + m

    @staticmethod
    def _clock(value: int) -> str:
        return f"{value // 60:02d}:{value % 60:02d}"


    def __init__(self, attractions):
        self.attractions = attractions
