const form = document.querySelector("#planner-form");
const results = document.querySelector("#results");
const resultsContent = document.querySelector("#results-content");
const errorBox = document.querySelector("#form-error");
const destinationSelect = document.querySelector("#destination-select");
const submitButton = form.querySelector('button[type="submit"]');

const money = (amount) => new Intl.NumberFormat("en-IN", {
  style: "currency", currency: "INR", maximumFractionDigits: 0
}).format(amount);

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function card(title, full = false) {
  const node = element("section", `result-card${full ? " full" : ""}`);
  node.append(element("h3", "", title));
  return node;
}

function addCostList(parent, entries) {
  const list = element("ul", "cost-list");
  entries.forEach(([label, amount, extraClass]) => {
    const row = element("li", extraClass || "");
    row.append(element("span", "", label), element("strong", "", money(amount)));
    list.append(row);
  });
  parent.append(list);
}

function renderPlan(plan) {
  resultsContent.replaceChildren();
  const header = element("div", "results-header");
  const heading = document.createElement("div");
  heading.append(element("p", "eyebrow", "YOUR COLLABORATIVE TRAVEL PLAN"));
  heading.append(element("h2", "", `A plan for ${plan.summary.destination}`));
  heading.append(element("p", "", `${plan.summary.start_date} — ${plan.summary.end_date} · ${plan.summary.travelers} traveler(s)`));
  const actions = element("div", "results-actions");
  const printButton = element("button", "small-button", "Save / print PDF");
  printButton.type = "button";
  printButton.addEventListener("click", () => window.print());
  actions.append(printButton);
  header.append(heading, actions);
  resultsContent.append(header);

  const summary = element("div", "summary-strip");
  [
    ["DESTINATION", plan.summary.destination],
    ["ESTIMATED TOTAL", money(plan.summary.estimated_total)],
    ["YOUR BUDGET", money(plan.summary.budget)],
    ["BUDGET CHECK", plan.summary.within_budget ? "Within budget" : "Over budget"]
  ].forEach(([label, value]) => {
    const item = element("div", "summary-item");
    item.append(element("small", "", label), element("strong", "", value));
    summary.append(item);
  });
  resultsContent.append(summary);

  const grid = element("div", "result-grid");
  const destinationCard = card("Destination & why");
  const destination = plan.destination.selected_destination;
  destinationCard.append(element("p", "", destination.description));
  destinationCard.append(element("p", "", destination.reason));
  destinationCard.append(element("p", "eyebrow", "IDEAS FOR YOUR VISIT"));
  destination.attractions.forEach((place) => destinationCard.append(element("span", "tag", place)));
  destinationCard.append(element("p", "disclaimer", destination.seasonal_guidance));
  grid.append(destinationCard);

  const budgetCard = card("Estimated trip budget");
  const estimate = plan.budget.estimate;
  addCostList(budgetCard, [
    ["Round-trip transport", estimate.transportation],
    ["Accommodation", estimate.accommodation],
    ["Food", estimate.food],
    ["Sightseeing", estimate.sightseeing],
    ["Emergency contingency (10%)", estimate.contingency],
    ["Estimated total", estimate.total, "cost-total"]
  ]);
  budgetCard.append(element("p", "disclaimer", `Food allowance is estimated for ${plan.food_and_accommodation.food_preference} meals.`));
  if (!estimate.is_within_budget) {
    budgetCard.append(element("p", "budget-warning", `After optimization, this estimate is ${money(Math.abs(estimate.budget_remaining))} over budget. Consider changing dates, destination, or trip length.`));
  } else if (plan.budget.optimized) {
    budgetCard.append(element("p", "disclaimer", estimate.optimization_note));
  }
  grid.append(budgetCard);

  const hotelCard = card("Stay options");
  const options = element("div", "hotel-options");
  plan.hotels.recommendations.forEach((option) => {
    const item = element("div", `hotel-option${option.category === plan.hotels.recommended_option.category ? " recommended" : ""}`);
    item.append(element("b", "", `${option.category}${option.category === plan.hotels.recommended_option.category ? " · Recommended" : ""}`));
    item.append(element("span", "", `${money(option.estimated_nightly_rate_per_room)} / room / night`));
    item.append(element("small", "", `Trip estimate: ${money(option.estimated_trip_cost)}`));
    item.append(element("small", "", `Areas: ${option.suggested_areas.join(", ")}`));
    options.append(item);
  });
  hotelCard.append(options, element("p", "disclaimer", plan.hotels.status_note));
  grid.append(hotelCard);

  const transportCard = card("Getting around");
  transportCard.append(element("p", "", `${plan.transportation.preference} · ${plan.transportation.route}`));
  transportCard.append(element("p", "", `Estimated round trip: ${money(plan.transportation.estimated_round_trip_cost)}`));
  transportCard.append(element("p", "disclaimer", plan.transportation.note));
  grid.append(transportCard);

  const itineraryCard = card("Day-by-day itinerary", true);
  plan.itinerary.days.forEach((day) => {
    const dayNode = element("div", "day-plan");
    const dayTitle = element("b", "");
    dayTitle.append(document.createTextNode(`Day ${day.day}`), element("span", "", day.date));
    dayNode.append(dayTitle);
    day.activities.forEach((activity) => {
      const row = element("div", "activity");
      row.append(element("time", "", activity.time), element("span", "", activity.activity));
      dayNode.append(row);
    });
    dayNode.append(element("p", "disclaimer", day.local_transport));
    itineraryCard.append(dayNode);
  });
  itineraryCard.append(element("p", "disclaimer", plan.itinerary.pacing_note));
  grid.append(itineraryCard);

  const summaryCard = card("Your trip at a glance");
  summaryCard.append(element("p", "", plan.final_summary));
  summaryCard.append(element("p", "eyebrow", "MONEY-SAVING IDEAS"));
  plan.money_saving_suggestions.forEach((suggestion) => {
    summaryCard.append(element("p", "", `• ${suggestion}`));
  });
  grid.append(summaryCard);

  const agentsCard = card("Agent handoff", true);
  const badges = element("div", "agent-status");
  plan.coordination.agents.forEach((name) => badges.append(element("span", "tag", `✓ ${name}`)));
  agentsCard.append(badges);
  if (plan.coordination.warnings.length) {
    plan.coordination.warnings.forEach((warning) => agentsCard.append(element("p", "budget-warning", warning)));
  }
  agentsCard.append(element("p", "disclaimer", plan.data_disclaimer));
  grid.append(agentsCard);

  resultsContent.append(grid);
  results.hidden = false;
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function loadDestinations() {
  try {
    const response = await fetch("/api/destinations");
    if (!response.ok) throw new Error("Could not load destinations.");
    const data = await response.json();
    data.destinations.forEach(({ name }) => {
      const option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      destinationSelect.append(option);
    });
  } catch (error) {
    errorBox.textContent = error.message;
    errorBox.hidden = false;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.hidden = true;
  const values = new FormData(form);
  const payload = {
    starting_location: values.get("starting_location").trim(),
    preferred_destination: values.get("preferred_destination") || null,
    start_date: values.get("start_date"),
    end_date: values.get("end_date"),
    total_budget: Number(values.get("total_budget")),
    travelers: Number(values.get("travelers")),
    preferences: values.getAll("preferences"),
    accommodation_preference: values.get("accommodation_preference"),
    transportation_preference: values.get("transportation_preference"),
    food_preference: values.get("food_preference")
  };
  submitButton.disabled = true;
  submitButton.firstElementChild.textContent = "Agents are coordinating…";
  try {
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((issue) => issue.msg).join(" ")
        : data.detail;
      throw new Error(detail || "Unable to build a plan. Check your details and try again.");
    }
    renderPlan(data);
  } catch (error) {
    errorBox.textContent = error.message || "Unable to reach the planner. Please try again.";
    errorBox.hidden = false;
  } finally {
    submitButton.disabled = false;
    submitButton.firstElementChild.textContent = "Build my travel plan";
  }
});

loadDestinations();
