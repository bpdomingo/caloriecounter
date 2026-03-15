export type MealStatus = "needs_estimate" | "estimating" | "estimated" | "edited";

export type NutritionTotals = {
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
};

export type MealComponent = {
  food_name: string;
  quantity: number;
  unit: string;
  calories?: number;
  protein?: number;
  carbs?: number;
  fat?: number;
  usda_fdc_id?: string;
};

export type MealEstimatePayload = {
  confidence?: string | null;
  explanation?: string | null;
  components: MealComponent[];
  totals: NutritionTotals;
};

export type Profile = {
  id?: number;
  name?: string | null;
  age?: number | null;
  activity_level?: string | null;
};

export type GoalPlan = {
  id?: number;
  calories_target: number;
  protein_target_g: number;
  carbs_target_g: number;
  fat_target_g: number;
  is_active?: boolean;
};

export type MealListItem = {
  id: number;
  timestamp: string;
  status: MealStatus;
  title: string;
  thumb_url?: string | null;
  effective_totals?: NutritionTotals | null;
  confidence_tier?: string | null;
};

export type MealDetail = {
  id: number;
  timestamp: string;
  status: MealStatus;
  text?: string | null;
  meal_label?: string | null;
  image_url?: string | null;
  estimate?: MealEstimatePayload | null;
  effective?: MealEstimatePayload | null;
  revisions: Array<{ id: number; created_at: string; payload: MealEstimatePayload }>;
};

export type DailyTotals = {
  date: string;
  totals: NutritionTotals;
  targets?: NutritionTotals | null;
  remaining?: NutritionTotals | null;
};

export type WeeklyTrends = {
  week_start: string;
  daily: Array<{ date: string; totals: NutritionTotals }>;
  averages: NutritionTotals;
  macro_split: Record<string, number>;
  streak: number;
};
