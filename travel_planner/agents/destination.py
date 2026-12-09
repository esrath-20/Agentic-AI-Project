from typing import Dict, List

from travel_planner.catalog import DESTINATIONS
from travel_planner.schemas import TravelRequest


class DestinationAgent:
    name = "Destination Agent"

    def run(self, request: TravelRequest) -> Dict:
        requested = (request.preferred_destination or "").strip().casefold()
        if requested:
            match = next(
                (place for place in DESTINATIONS if place["name"].casefold() == requested),
                None,
            )
            if match is None:
                supported = ", ".join(place["name"] for place in DESTINATIONS)
                raise ValueError(
                    "Destination is not in the planner's curated guide. "
                    f"Choose one of: {supported}."
                )
            selected = [match]
        else:
            selected = sorted(
                DESTINATIONS,
                key=lambda place: (
                    -len(set(request.preferences) & set(place["preferences"])),
                    place["cost_factor"],
                    place["name"],
                ),
            )[:3]

        recommendations: List[Dict] = []
        for place in selected:
            matched = sorted(set(request.preferences) & set(place["preferences"]))
            recommendations.append(
                {
                    "name": place["name"],
                    "description": place["description"],
                    "attractions": place["attractions"],
                    "areas": place["areas"],
                    "seasonal_guidance": place["season_note"],
                    "reason": (
                        f"Matches {', '.join(matched)} interests."
                        if matched
                        else "Selected from the curated destination guide; add interests for more tailored suggestions."
                    ),
                    "cost_factor": place["cost_factor"],
                    "matched_preferences": matched,
                }
            )

        return {
            "agent": self.name,
            "recommendations": recommendations,
            "selected_destination": recommendations[0],
            "data_note": "Seasonal guidance is general planning context, not a live weather forecast.",
        }
