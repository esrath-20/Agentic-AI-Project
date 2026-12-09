from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from travel_planner.coordinator import CoordinatorAgent
from travel_planner.schemas import TravelRequest


ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="Intelligent Multi-Agent Travel Planner", version="1.0.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
coordinator = CoordinatorAgent()


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}


@app.get("/api/destinations")
def destinations():
    from travel_planner.catalog import DESTINATIONS

    return {
        "destinations": [
            {"name": place["name"], "description": place["description"]}
            for place in DESTINATIONS
        ]
    }


@app.post("/api/plan")
def create_plan(request: TravelRequest):
    try:
        return coordinator.run(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
