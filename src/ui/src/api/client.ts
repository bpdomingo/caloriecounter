import type {
  DailyTotals,
  GoalPlan,
  MealComponent,
  MealDetail,
  MealListItem,
  Profile,
  WeeklyTrends
} from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function handleResponse<T>(response: Response | Promise<Response>): Promise<T> {
  const resolved = await response;
  if (!resolved.ok) {
    const message = await resolved.text();
    throw new Error(message || "Request failed");
  }
  return resolved.json() as Promise<T>;
}

export function getProfile(): Promise<Profile | null> {
  return handleResponse(fetch(`${API_BASE}/profile/`));
}

export function updateProfile(payload: Profile): Promise<Profile> {
  return handleResponse(
    fetch(`${API_BASE}/profile/`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    })
  );
}

export function getActiveGoal(): Promise<GoalPlan | null> {
  return handleResponse(fetch(`${API_BASE}/goals/active`));
}

export function setActiveGoal(payload: GoalPlan): Promise<GoalPlan> {
  return handleResponse(
    fetch(`${API_BASE}/goals/active`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    })
  );
}

export function listMeals(date: string): Promise<MealListItem[]> {
  return handleResponse(fetch(`${API_BASE}/meals/?date=${date}`));
}

export function createMeal(payload: {
  text?: string;
  timestamp?: string;
  meal_label?: string;
  components?: MealComponent[];
  image?: File | null;
}): Promise<MealDetail> {
  const form = new FormData();
  if (payload.text) form.append("text", payload.text);
  if (payload.timestamp) form.append("timestamp", payload.timestamp);
  if (payload.meal_label) form.append("meal_label", payload.meal_label);
  if (payload.components) form.append("components", JSON.stringify(payload.components));
  if (payload.image) form.append("image", payload.image);
  return handleResponse(
    fetch(`${API_BASE}/meals/`, {
      method: "POST",
      body: form
    })
  );
}

export function getMeal(mealId: number): Promise<MealDetail> {
  return handleResponse(fetch(`${API_BASE}/meals/${mealId}`));
}

export function retryEstimate(mealId: number): Promise<MealDetail> {
  return handleResponse(fetch(`${API_BASE}/meals/${mealId}/retry-estimate`, { method: "POST" }));
}

export function createRevision(mealId: number, components: MealComponent[]): Promise<MealDetail> {
  return handleResponse(
    fetch(`${API_BASE}/meals/${mealId}/revisions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ components })
    })
  );
}

export function revertEstimate(mealId: number): Promise<MealDetail> {
  return handleResponse(fetch(`${API_BASE}/meals/${mealId}/revert`, { method: "POST" }));
}

export function getDailyTotals(date: string): Promise<DailyTotals> {
  return handleResponse(fetch(`${API_BASE}/totals/daily?date=${date}`));
}

export function getWeeklyTrends(weekStart: string): Promise<WeeklyTrends> {
  return handleResponse(fetch(`${API_BASE}/trends/weekly?weekStart=${weekStart}`));
}
