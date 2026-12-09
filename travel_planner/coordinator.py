from typing import Dict

from travel_planner.agents.budget import BudgetAgent
from travel_planner.agents.destination import DestinationAgent
from travel_planner.agents.hotel import HotelAgent
from travel_planner.agents.itinerary import ItineraryAgent
from travel_planner.schemas import TravelRequest


class CoordinatorAgent:
    """Runs specialist agents in dependency order and resolves budget conflicts."""

    def __init__(self):
        self.destination_agent = DestinationAgent()
        self.budget_agent = BudgetAgent()
        self.hotel_agent = HotelAgent()
        self.itinerary_agent = ItineraryAgent()

    def run(self, request: TravelRequest) -> Dict:
        destination_result = self.destination_agent.run(request)
        destination = destination_result["selected_destination"]

        budget_result = self.budget_agent.run(request, destination)
        optimized = False
        if not budget_result["estimate"]["is_within_budget"]:
            budget_result = self.budget_agent.optimize(request, destination)
            optimized = True

        hotel_result = self.hotel_agent.run(request, destination, budget_result["estimate"])
        itinerary_result = self.itinerary_agent.run(request, destination)
        estimate = budget_result["estimate"]
        return {
            "summary": {
                "destination": destination["name"],
                "start_date": request.start_date.isoformat(),
                "end_date": request.end_date.isoformat(),
                "travelers": request.travelers,
                "estimated_total": estimate["total"],
                "budget": request.total_budget,
                "within_budget": estimate["is_within_budget"],
                "currency": "INR",
            },
            "destination": destination_result,
            "budget": budget_result,
            "hotels": hotel_result,
            "itinerary": itinerary_result,
            "transportation": {
                "preference": request.transportation_preference,
                "estimated_round_trip_cost": estimate["transportation"],
                "route": f"{request.starting_location} to {destination['name']} and return",
                "verified": False,
                "note": "Planning allowance only; no route, schedule, ticket inventory, or fare API is connected.",
            },
            "food_and_accommodation": {
                "food_estimate": estimate["food"],
                "food_preference": request.food_preference,
                "accommodation_estimate": estimate["accommodation"],
                "accommodation_category": estimate["estimated_tier"],
            },
            "money_saving_suggestions": [
                "Compare current fares across transport operators before booking.",
                "Travel on weekdays or outside peak dates where your schedule allows.",
                "Choose lodging near the planned sights to limit local transfers.",
                "Confirm attraction hours and entry fees using official sources.",
            ],
            "final_summary": self._final_summary(request, destination, estimate),
            "coordination": {
                "agents": [
                    self.destination_agent.name,
                    self.budget_agent.name,
                    self.hotel_agent.name,
                    self.itinerary_agent.name,
                    "Coordinator Agent",
                ],
                "budget_optimization_attempted": optimized,
                "warnings": (
                    []
                    if estimate["is_within_budget"]
                    else ["Even after cost optimization, the estimated total exceeds the supplied budget."]
                ),
            },
            "data_disclaimer": (
                "This plan uses curated destination guidance and indicative cost assumptions. "
                "It does not include verified live weather, hotel availability, ticket fares, "
                "or booking confirmations."
            ),
        }

    @staticmethod
    def _final_summary(request: TravelRequest, destination: Dict, estimate: Dict) -> str:
        fit = "within" if estimate["is_within_budget"] else "above"
        return (
            f"{destination['name']} is recommended for {request.travelers} traveler(s), "
            f"from {request.start_date.isoformat()} to {request.end_date.isoformat()}. "
            f"The estimated trip total is ₹{estimate['total']:,}, which is {fit} "
            f"the ₹{request.total_budget:,} budget. Estimates are not live quotes."
        )
