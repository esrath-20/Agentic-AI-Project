# Intelligent Multi-Agent Travel Planner

A runnable travel-planning application with a browser dashboard and a Python API. Five specialized components collaborate through structured data; the result is a coordinated estimate and itinerary, not a chatbot response.

## Architecture and agent communication

```text
Browser form
    │ POST /api/plan
    ▼
Coordinator Agent
    ├── Destination Agent ── curated destination guide, interests, attractions
    ├── Budget Agent ─────── estimates transport, stay, food, sightseeing, contingency
    ├── Hotel Agent ──────── compares lodging categories and suggested areas
    └── Itinerary Agent ──── schedules two main sights/day, meals, and breaks
            ▲
            └── Coordinator checks budget; if needed, requests a leaner estimate
    │
    ▼
Coordinated JSON plan → dashboard → browser print / Save as PDF
```

The Coordinator invokes the agents in dependency order: the destination result informs the estimates, the budget result informs the lodging recommendation, and the selected destination informs the itinerary. It checks the resulting total and calls the Budget Agent's optimization path if the estimate exceeds the user's limit. It returns both the specialists' results and a user-facing combined plan. Each specialist is a separate Python class in `travel_planner/agents/`.

The planner currently uses a small curated India destination guide and transparent cost assumptions. It does **not** connect to an LLM, booking service, live maps, or weather service. Seasonal notes are general guidance, and transport/accommodation amounts are estimates. Hotel names, star ratings, live availability, fares, weather forecasts, and booking confirmations are never fabricated. Add verified data providers before presenting those as live facts.

## Project structure

```text
.
├── README.md
├── requirements.txt
├── static/
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── tests/
│   └── test_planner.py
└── travel_planner/
    ├── agents/
    │   ├── budget.py
    │   ├── destination.py
    │   ├── hotel.py
    │   └── itinerary.py
    ├── api.py
    ├── catalog.py
    ├── coordinator.py
    └── schemas.py
```

## Install and run

Use Python 3.10 or newer. From the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn travel_planner.api:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The API schema is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Deploy to Render

This repository includes a Render Blueprint in `render.yaml`. To deploy:

1. Push the project to a GitHub repository.
2. In Render, choose **New +** → **Blueprint** and connect the repository.
3. Review the `intelligent-travel-planner` web service and deploy it.

The Blueprint installs `requirements.txt`, starts Uvicorn on Render's assigned
`PORT`, and uses `/health` for service health checks. Once the deploy finishes,
open the service URL provided by Render.

## Use and expected output

Enter an origin, trip dates, budget, party size, and preferences. Pick a destination or leave it blank for up to three suggestions. The page displays:

- Recommended destination, reasoning, attractions, and general seasonal guidance
- An INR estimate for transport, accommodation, meals, sightseeing, and contingency
- Budget/standard/luxury lodging categories, suggested areas, and estimated costs
- A day-wise schedule with meal and rest breaks
- Transport details, saving ideas, agent handoff, and a final summary

The dashboard's **Save / print PDF** button opens the browser print dialog; select “Save as PDF” to download a copy.

### API example

`POST /api/plan` accepts JSON such as:

```json
{
  "starting_location": "Bengaluru",
  "preferred_destination": "Jaipur",
  "start_date": "2027-01-10",
  "end_date": "2027-01-13",
  "total_budget": 100000,
  "travelers": 2,
  "preferences": ["Historical Places", "Shopping"],
  "accommodation_preference": "Standard",
  "transportation_preference": "Train",
  "food_preference": "Vegetarian"
}
```

`GET /api/destinations` returns the currently supported destination list. Unsupported explicit destinations and invalid request fields receive an HTTP 422 validation response.

## Tests

With dependencies installed, run:

```powershell
python -m unittest discover -s tests -v
```

Tests cover preference matching, full agent coordination, budget optimization, date validation, unsupported destinations, and the no-fabricated-hotel-data behavior.

## Current estimate assumptions

- Transport is a generalized round-trip allowance, not a route-specific fare.
- Accommodation assumes two travelers per room and uses indicative nightly rates.
- Food and sightseeing use per-person daily allowances; a 10% contingency is added.
- If over budget, the Coordinator requests the Budget Agent to use the Budget lodging tier and reduce optional sightseeing allowance. If still over budget, that conflict is explicitly shown.
- A one-day trip has no accommodation nights. Attraction hours and local transit details should be checked with current official sources.
