from datetime import timedelta
from typing import Dict, List

from travel_planner.schemas import TravelRequest


class ItineraryAgent:
    name = "Itinerary Agent"

    def run(self, request: TravelRequest, destination: Dict) -> Dict:
        days = (request.end_date - request.start_date).days + 1
        attractions = destination["attractions"]
        plan: List[Dict] = []
        for index in range(days):
            first = attractions[(index * 2) % len(attractions)]
            second = attractions[(index * 2 + 1) % len(attractions)]
            day_date = request.start_date + timedelta(days=index)
            activities = [
                {"time": "09:00", "activity": f"Visit {first}", "type": "sightseeing"},
                {"time": "12:30", "activity": "Lunch break; choose a nearby restaurant", "type": "meal"},
                {"time": "14:00", "activity": f"Explore {second}", "type": "sightseeing"},
                {"time": "16:30", "activity": "Rest or enjoy unstructured local time", "type": "rest"},
                {"time": "19:00", "activity": "Dinner; follow your selected food preference", "type": "meal"},
            ]
            plan.append(
                {
                    "day": index + 1,
                    "date": day_date.isoformat(),
                    "activities": activities,
                    "local_transport": "Use local transit, walking, or a metered/verified ride; check current routes and fares.",
                }
            )
        return {
            "agent": self.name,
            "days": plan,
            "pacing_note": "Two main sights per day, with meal and rest breaks; check attraction opening hours before visiting.",
        }
