from math import ceil
from typing import Dict

from travel_planner.catalog import ACCOMMODATION_RATES, TRANSPORT_RATES
from travel_planner.schemas import TravelRequest


class BudgetAgent:
    name = "Budget Agent"

    def _calculate(self, request: TravelRequest, destination: Dict, tier: str) -> Dict:
        days = (request.end_date - request.start_date).days + 1
        nights = (request.end_date - request.start_date).days
        factor = destination["cost_factor"]
        rooms = ceil(request.travelers / 2)

        transport_rate = TRANSPORT_RATES[request.transportation_preference]
        transport = round(
            transport_rate * factor
            * (1 if request.transportation_preference == "Car" else request.travelers)
        )
        accommodation = round(ACCOMMODATION_RATES[tier] * factor * rooms * nights)
        food_rate = {"Budget": 500, "Standard": 850, "Luxury": 1500}[tier]
        food_preference_factor = {
            "Vegetarian": 1.0,
            "Both": 1.05,
            "Non-Vegetarian": 1.1,
        }[request.food_preference]
        food = round(
            food_rate * factor * food_preference_factor * request.travelers * days
        )
        sightseeing = round(450 * factor * request.travelers * days)
        subtotal = transport + accommodation + food + sightseeing
        contingency = round(subtotal * 0.10)
        total = subtotal + contingency
        return {
            "currency": "INR",
            "transportation": transport,
            "accommodation": accommodation,
            "food": food,
            "sightseeing": sightseeing,
            "contingency": contingency,
            "total": total,
            "requested_tier": request.accommodation_preference,
            "estimated_tier": tier,
            "rooms_assumed": rooms,
            "nights": nights,
            "is_within_budget": total <= request.total_budget,
            "budget_remaining": round(request.total_budget - total),
            "assumptions": [
                f"Transport is a broad round-trip planning allowance from {request.starting_location}; it is not a live quote.",
                f"Accommodation assumes {rooms} room(s), two travelers per room, at an indicative nightly rate.",
                f"Food allowance reflects the {request.food_preference} preference; sightseeing uses a per-person daily planning allowance.",
                "Attraction entry prices and meal costs vary by venue.",
                "A 10% contingency is included. All amounts are estimates, not bookings or guaranteed prices.",
            ],
        }

    def run(self, request: TravelRequest, destination: Dict) -> Dict:
        estimate = self._calculate(request, destination, request.accommodation_preference)
        return {"agent": self.name, "estimate": estimate, "optimized": False}

    def optimize(self, request: TravelRequest, destination: Dict) -> Dict:
        """Recalculate with the least expensive room tier and leaner activity allowance."""
        estimate = self._calculate(request, destination, "Budget")
        if estimate["total"] > request.total_budget:
            # Keep the original estimate methodology transparent; only trim optional
            # sightseeing spend when it can bring the plan closer to the budget.
            days = (request.end_date - request.start_date).days + 1
            factor = destination["cost_factor"]
            original_sightseeing = estimate["sightseeing"]
            lean_sightseeing = round(250 * factor * request.travelers * days)
            reduction = original_sightseeing - lean_sightseeing
            estimate["sightseeing"] = lean_sightseeing
            estimate["contingency"] = round(
                (estimate["transportation"] + estimate["accommodation"] + estimate["food"]
                 + estimate["sightseeing"]) * 0.10
            )
            estimate["total"] = (
                estimate["transportation"] + estimate["accommodation"] + estimate["food"]
                + estimate["sightseeing"] + estimate["contingency"]
            )
            estimate["budget_remaining"] = round(request.total_budget - estimate["total"])
            estimate["is_within_budget"] = estimate["total"] <= request.total_budget
            estimate["optimization_note"] = (
                "Used Budget accommodation and reduced the optional sightseeing allowance "
                f"by ₹{reduction:,}."
            )
        else:
            estimate["optimization_note"] = "Used the Budget accommodation tier."
        return {"agent": self.name, "estimate": estimate, "optimized": True}
