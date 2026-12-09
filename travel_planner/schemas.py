from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, model_validator


TravelPreference = Literal[
    "Adventure",
    "Nature",
    "Historical Places",
    "Beaches",
    "Shopping",
    "Religious Places",
    "Food",
]


class TravelRequest(BaseModel):
    starting_location: str = Field(min_length=2, max_length=100)
    preferred_destination: Optional[str] = Field(default=None, max_length=100)
    start_date: date
    end_date: date
    total_budget: float = Field(gt=0, le=100_000_000)
    travelers: int = Field(ge=1, le=30)
    preferences: List[TravelPreference] = Field(default_factory=list, max_length=7)
    accommodation_preference: Literal["Budget", "Standard", "Luxury"] = "Standard"
    transportation_preference: Literal["Bus", "Train", "Flight", "Car"] = "Train"
    food_preference: Literal["Vegetarian", "Non-Vegetarian", "Both"] = "Both"

    @model_validator(mode="after")
    def validate_trip_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("Travel end date must be on or after the start date.")
        return self
