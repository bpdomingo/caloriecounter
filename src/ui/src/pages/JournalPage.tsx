import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createMeal, getDailyTotals, listMeals } from "../api/client";
import type { MealComponent } from "../api/types";
import ConfidenceBadge from "../components/ConfidenceBadge";
import StatusBadge from "../components/StatusBadge";
import { addDays, formatDate } from "../lib/date";

export default function JournalPage() {
  const queryClient = useQueryClient();
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [text, setText] = useState("");
  const [quantity, setQuantity] = useState<number | "">("");
  const [unit, setUnit] = useState("serving");
  const [mealLabel, setMealLabel] = useState("lunch");
  const [image, setImage] = useState<File | null>(null);

  const dateKey = useMemo(() => formatDate(selectedDate), [selectedDate]);
  const mealsQuery = useQuery({
    queryKey: ["meals", dateKey],
    queryFn: () => listMeals(dateKey),
    refetchInterval: (data) =>
      Array.isArray(data) && data.some((meal) => meal.status === "estimating") ? 3000 : false
  });
  const totalsQuery = useQuery({
    queryKey: ["totals", dateKey],
    queryFn: () => getDailyTotals(dateKey)
  });

  const createMealMutation = useMutation({
    mutationFn: createMeal,
    onMutate: (variables) => {
      console.info("Submitting meal payload", variables);
    },
    onSuccess: () => {
      console.info("Meal created successfully");
      queryClient.invalidateQueries({ queryKey: ["meals", dateKey] });
      queryClient.invalidateQueries({ queryKey: ["totals", dateKey] });
      setText("");
      setQuantity("");
      setUnit("serving");
      setImage(null);
    },
    onError: (error) => {
      console.error("Meal creation failed", error);
    }
  });

  const submitMeal = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const components: MealComponent[] | undefined =
      text && quantity !== ""
        ? [
            {
              food_name: text,
              quantity: Number(quantity),
              unit
            }
          ]
        : undefined;
    createMealMutation.mutate({
      text: text || undefined,
      meal_label: mealLabel,
      components,
      image
    });
  };

  const totals = totalsQuery.data?.totals;
  const targets = totalsQuery.data?.targets;
  const remaining = totalsQuery.data?.remaining;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Daily Journal</h1>
        <div className="flex items-center gap-2">
          <button
            className="rounded border border-slate-700 px-3 py-1 text-sm"
            onClick={() => setSelectedDate((current) => addDays(current, -1))}
          >
            Prev
          </button>
          <span className="text-sm text-slate-300">{dateKey}</span>
          <button
            className="rounded border border-slate-700 px-3 py-1 text-sm"
            onClick={() => setSelectedDate((current) => addDays(current, 1))}
          >
            Next
          </button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Totals</h2>
          <div className="mt-2 space-y-1 text-sm">
            <div>Calories: {totals?.calories.toFixed(0) ?? 0}</div>
            <div>Protein: {totals?.protein.toFixed(0) ?? 0} g</div>
            <div>Carbs: {totals?.carbs.toFixed(0) ?? 0} g</div>
            <div>Fat: {totals?.fat.toFixed(0) ?? 0} g</div>
          </div>
        </div>
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Targets</h2>
          <div className="mt-2 space-y-1 text-sm">
            <div>Calories: {targets?.calories.toFixed(0) ?? "--"}</div>
            <div>Protein: {targets?.protein.toFixed(0) ?? "--"} g</div>
            <div>Carbs: {targets?.carbs.toFixed(0) ?? "--"} g</div>
            <div>Fat: {targets?.fat.toFixed(0) ?? "--"} g</div>
          </div>
        </div>
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Remaining</h2>
          <div className="mt-2 space-y-1 text-sm">
            <div>Calories: {remaining?.calories.toFixed(0) ?? "--"}</div>
            <div>Protein: {remaining?.protein.toFixed(0) ?? "--"} g</div>
            <div>Carbs: {remaining?.carbs.toFixed(0) ?? "--"} g</div>
            <div>Fat: {remaining?.fat.toFixed(0) ?? "--"} g</div>
          </div>
        </div>
      </div>

      <div className="rounded border border-slate-800 bg-slate-900 p-4">
        <h2 className="text-lg font-medium">Add Meal</h2>
        <form className="mt-4 grid gap-3 md:grid-cols-2" onSubmit={submitMeal}>
          <label className="block text-sm">
            Meal label
            <select
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              value={mealLabel}
              onChange={(event) => setMealLabel(event.target.value)}
            >
              <option value="breakfast">Breakfast</option>
              <option value="lunch">Lunch</option>
              <option value="dinner">Dinner</option>
              <option value="snack">Snack</option>
            </select>
          </label>
          <label className="block text-sm">
            Food text
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="e.g. chicken salad"
            />
          </label>
          <label className="block text-sm">
            Quantity
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="number"
              value={quantity}
              onChange={(event) => setQuantity(event.target.value === "" ? "" : Number(event.target.value))}
            />
          </label>
          <label className="block text-sm">
            Unit
            <select
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              value={unit}
              onChange={(event) => setUnit(event.target.value)}
            >
              <option value="serving">Serving</option>
              <option value="g">g</option>
              <option value="oz">oz</option>
            </select>
          </label>
          <label className="block text-sm md:col-span-2">
            Photo (optional)
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="file"
              accept="image/*"
              onChange={(event) => setImage(event.target.files ? event.target.files[0] : null)}
            />
          </label>
          <button
            className="rounded bg-emerald-500 px-4 py-2 font-medium text-slate-900"
            type="submit"
            disabled={createMealMutation.isPending}
          >
            {createMealMutation.isPending ? "Saving..." : "Save Meal"}
          </button>
        </form>
      </div>

      <div className="space-y-3">
        <h2 className="text-lg font-medium">Meals</h2>
        {mealsQuery.data?.length ? (
          mealsQuery.data.map((meal) => (
            <div key={meal.id} className="flex items-center justify-between rounded border border-slate-800 bg-slate-900 p-4">
              <div>
                <Link className="text-base font-semibold hover:underline" to={`/meals/${meal.id}`}>
                  {meal.title}
                </Link>
                <div className="mt-2 flex flex-wrap items-center gap-2 text-xs">
                  <StatusBadge status={meal.status} />
                  <ConfidenceBadge tier={meal.confidence_tier} />
                </div>
              </div>
              <div className="text-right text-sm text-slate-300">
                <div>{meal.effective_totals?.calories.toFixed(0) ?? "--"} cal</div>
                <div className="text-xs">
                  P {meal.effective_totals?.protein.toFixed(0) ?? "--"} g · C{" "}
                  {meal.effective_totals?.carbs.toFixed(0) ?? "--"} g · F{" "}
                  {meal.effective_totals?.fat.toFixed(0) ?? "--"} g
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="rounded border border-slate-800 bg-slate-900 p-4 text-sm text-slate-300">
            No meals yet for this date.
          </div>
        )}
      </div>
    </div>
  );
}
