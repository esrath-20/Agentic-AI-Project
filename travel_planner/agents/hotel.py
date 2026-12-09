from typing import Dict

from travel_planner.catalog import ACCOMMODATION_RATES
from travel_planner.schemas import TravelRequest


class HotelAgent:
    name = "Hotel Agent"

    def run(self, request: TravelRequest, destination: Dict, budget: Dict) -> Dict:
        nights = budget["nights"]
        rooms = budget["rooms_assumed"]
        factor = destination["cost_factor"]
        options = []
        for tier, nightly_rate in ACCOMMODATION_RATES.items():
            options.append(
                {
                    "category": tier,
                    "suggested_areas": destination["areas"],
                    "estimated_nightly_rate_per_room": round(nightly_rate * factor),
                    "estimated_trip_cost": round(nightly_rate * factor * rooms * nights),
                    "rating": None,
                    "availability": "Not checked",
                    "property_names": [],
                }
            )
        selected_tier = budget["estimated_tier"]
        selected = next(option for option in options if option["category"] == selected_tier)
        return {
            "agent": self.name,
            "recommendations": options,
            "recommended_option": selected,
            "status_note": (
                "No hotel-search provider is connected. These are accommodation categories, "
                "suggested areas, and indicative estimates only; property names, ratings, "
                "availability, and booking prices are not verified."
            ),
        }
