import unittest
from datetime import date

from pydantic import ValidationError

from travel_planner.coordinator import CoordinatorAgent
from travel_planner.schemas import TravelRequest


def sample_request(**overrides):
    values = {
        "starting_location": "Bengaluru",
        "start_date": date(2027, 1, 10),
        "end_date": date(2027, 1, 13),
        "total_budget": 100_000,
        "travelers": 2,
        "preferences": ["Historical Places", "Shopping"],
        "accommodation_preference": "Standard",
        "transportation_preference": "Train",
        "food_preference": "Vegetarian",
    }
    values.update(overrides)
    return TravelRequest(**values)


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.coordinator = CoordinatorAgent()

    def test_preference_based_recommendations_and_complete_plan(self):
        plan = self.coordinator.run(sample_request())

        selected = plan["destination"]["selected_destination"]
        self.assertEqual(
            set(selected["matched_preferences"]),
            {"Historical Places", "Shopping"},
        )
        self.assertEqual(len(plan["destination"]["recommendations"]), 3)
        self.assertEqual(len(plan["itinerary"]["days"]), 4)
        self.assertEqual(len(plan["coordination"]["agents"]), 5)
        self.assertIn("not include verified live weather", plan["data_disclaimer"])
        self.assertEqual(plan["summary"]["estimated_total"], plan["budget"]["estimate"]["total"])

    def test_coordinator_requests_budget_optimization(self):
        plan = self.coordinator.run(sample_request(total_budget=1))

        self.assertTrue(plan["coordination"]["budget_optimization_attempted"])
        self.assertEqual(plan["budget"]["estimate"]["estimated_tier"], "Budget")
        self.assertFalse(plan["summary"]["within_budget"])
        self.assertTrue(plan["coordination"]["warnings"])

    def test_hotel_agent_does_not_claim_live_availability(self):
        plan = self.coordinator.run(sample_request(preferred_destination="Goa"))

        self.assertEqual(plan["hotels"]["recommended_option"]["availability"], "Not checked")
        self.assertIsNone(plan["hotels"]["recommended_option"]["rating"])
        self.assertEqual(plan["hotels"]["recommended_option"]["property_names"], [])

    def test_food_preference_changes_meal_allowance(self):
        vegetarian = self.coordinator.run(
            sample_request(food_preference="Vegetarian")
        )
        non_vegetarian = self.coordinator.run(
            sample_request(food_preference="Non-Vegetarian")
        )

        self.assertGreater(
            non_vegetarian["budget"]["estimate"]["food"],
            vegetarian["budget"]["estimate"]["food"],
        )

    def test_unknown_destination_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "curated guide"):
            self.coordinator.run(sample_request(preferred_destination="Atlantis"))

    def test_end_date_cannot_precede_start_date(self):
        with self.assertRaises(ValidationError):
            sample_request(end_date=date(2027, 1, 9))

    def test_day_trip_has_no_accommodation_nights(self):
        plan = self.coordinator.run(
            sample_request(start_date=date(2027, 1, 10), end_date=date(2027, 1, 10))
        )

        self.assertEqual(plan["budget"]["estimate"]["nights"], 0)
        self.assertEqual(plan["budget"]["estimate"]["accommodation"], 0)
        self.assertEqual(len(plan["itinerary"]["days"]), 1)


if __name__ == "__main__":
    unittest.main()
