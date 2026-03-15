import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createRevision, getMeal, retryEstimate, revertEstimate } from "../api/client";
import type { MealComponent, MealEstimatePayload } from "../api/types";
import ConfidenceBadge from "../components/ConfidenceBadge";
import StatusBadge from "../components/StatusBadge";

function formatValue(value: number | undefined, digits = 1): string {
  return value == null ? "-" : value.toFixed(digits);
}

function isFallbackExplanation(explanation?: string | null): boolean {
  return (explanation || "").toLowerCase().includes("fallback estimate");
}

function MealBreakdownPanel({ title, payload }: { title: string; payload?: MealEstimatePayload | null }) {
  if (!payload) {
    return (
      <div className="rounded border border-slate-800 bg-slate-900 p-4">
        <h2 className="text-sm font-semibold text-slate-300">{title}</h2>
        <div className="mt-2 text-sm text-slate-400">No breakdown available yet.</div>
      </div>
    );
  }

  return (
    <div className="rounded border border-slate-800 bg-slate-900 p-4">
      <h2 className="text-sm font-semibold text-slate-300">{title}</h2>
      <div className="mt-3 overflow-x-auto">
        <table className="min-w-full text-left text-xs text-slate-300">
          <thead className="text-slate-400">
            <tr className="border-b border-slate-800">
              <th className="px-2 py-2 font-medium">Interpreted item</th>
              <th className="px-2 py-2 font-medium">Qty / unit</th>
              <th className="px-2 py-2 font-medium">Calories</th>
              <th className="px-2 py-2 font-medium">Protein</th>
              <th className="px-2 py-2 font-medium">Carbs</th>
              <th className="px-2 py-2 font-medium">Fat</th>
              <th className="px-2 py-2 font-medium">USDA FDC</th>
            </tr>
          </thead>
          <tbody>
            {payload.components.map((component, index) => (
              <tr key={component.component_id ?? `component-${index}`} className="border-b border-slate-800/70">
                <td className="px-2 py-2">{component.food_name}</td>
                <td className="px-2 py-2">
                  {component.quantity} {component.unit}
                </td>
                <td className="px-2 py-2">{formatValue(component.calories, 0)}</td>
                <td className="px-2 py-2">{formatValue(component.protein)} g</td>
                <td className="px-2 py-2">{formatValue(component.carbs)} g</td>
                <td className="px-2 py-2">{formatValue(component.fat)} g</td>
                <td className="px-2 py-2">{component.usda_fdc_id ?? "-"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <details className="mt-3">
        <summary className="cursor-pointer text-xs text-slate-400 hover:text-slate-200">Raw breakdown JSON</summary>
        <pre className="mt-2 max-h-56 overflow-auto rounded border border-slate-800 bg-slate-950 p-3 text-xs text-slate-300">
          {JSON.stringify(payload.components, null, 2)}
        </pre>
      </details>
    </div>
  );
}

export default function MealDetailPage() {
  const { id } = useParams();
  const mealId = Number(id);
  const queryClient = useQueryClient();
  const mealQuery = useQuery({
    queryKey: ["meal", mealId],
    queryFn: () => getMeal(mealId),
    enabled: Number.isFinite(mealId),
    refetchInterval: (data) => (data?.status === "estimating" ? 3000 : false)
  });
  const retryMutation = useMutation({
    mutationFn: () => retryEstimate(mealId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["meal", mealId] })
  });
  const revisionMutation = useMutation({
    mutationFn: (components: MealComponent[]) => createRevision(mealId, components),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["meal", mealId] })
  });
  const revertMutation = useMutation({
    mutationFn: () => revertEstimate(mealId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["meal", mealId] })
  });

  const [components, setComponents] = useState<MealComponent[]>([]);

  useEffect(() => {
    if (mealQuery.data?.effective?.components?.length) {
      setComponents(mealQuery.data.effective.components);
    } else if (mealQuery.data?.estimate?.components?.length) {
      setComponents(mealQuery.data.estimate.components);
    }
  }, [mealQuery.data]);

  const updateComponent = (index: number, field: keyof MealComponent, value: string) => {
    setComponents((current) =>
      current.map((component, idx) =>
        idx === index ? { ...component, [field]: field === "quantity" ? Number(value) : value } : component
      )
    );
  };

  const addComponent = () => {
    setComponents((current) => [...current, { food_name: "", quantity: 1, unit: "serving" }]);
  };

  const submitRevision = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    revisionMutation.mutate(components);
  };

  if (mealQuery.isLoading) {
    return <div>Loading...</div>;
  }

  if (!mealQuery.data) {
    return <div>Meal not found.</div>;
  }

  const { estimate, effective, status, revisions } = mealQuery.data;
  const showFallbackWarning = isFallbackExplanation(estimate?.explanation);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Meal Detail</h1>
        <div className="flex items-center gap-2">
          <StatusBadge status={status} />
          <ConfidenceBadge tier={estimate?.confidence} />
        </div>
      </div>

      {mealQuery.data.image_url ? (
        <img
          src={mealQuery.data.image_url}
          alt="Meal"
          className="max-h-72 rounded border border-slate-800 object-cover"
        />
      ) : null}

      {showFallbackWarning ? (
        <div className="rounded border border-amber-700 bg-amber-950/40 p-3 text-sm text-amber-100">
          Image interpreter fallback is active. `GEMINI_API_KEY` is missing, so photo uploads may produce generic/similar
          estimates.
        </div>
      ) : null}

      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Estimated</h2>
          {estimate ? (
            <div className="mt-2 space-y-2 text-sm">
              <div>Calories: {estimate.totals.calories.toFixed(0)}</div>
              <div>
                Protein {estimate.totals.protein.toFixed(0)} g · Carbs {estimate.totals.carbs.toFixed(0)} g · Fat{" "}
                {estimate.totals.fat.toFixed(0)} g
              </div>
              <p className="text-xs text-slate-400">{estimate.explanation}</p>
              <ul className="text-xs text-slate-400">
                {estimate.components.map((component, index) => (
                  <li key={component.component_id ?? `estimate-component-${index}`}>
                    {component.food_name} · {component.quantity} {component.unit}
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <div className="text-sm text-slate-400">No estimate yet.</div>
          )}
        </div>
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Effective</h2>
          {effective ? (
            <div className="mt-2 space-y-2 text-sm">
              <div>Calories: {effective.totals.calories.toFixed(0)}</div>
              <div>
                Protein {effective.totals.protein.toFixed(0)} g · Carbs {effective.totals.carbs.toFixed(0)} g · Fat{" "}
                {effective.totals.fat.toFixed(0)} g
              </div>
              <p className="text-xs text-slate-400">{effective.explanation}</p>
              <ul className="text-xs text-slate-400">
                {effective.components.map((component, index) => (
                  <li key={component.component_id ?? `effective-component-${index}`}>
                    {component.food_name} · {component.quantity} {component.unit}
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <div className="text-sm text-slate-400">No effective totals yet.</div>
          )}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <MealBreakdownPanel title="Estimated Breakdown (LLM interpretation + USDA grounding)" payload={estimate} />
        <MealBreakdownPanel title="Effective Breakdown (after edits)" payload={effective} />
      </div>

      <div className="rounded border border-slate-800 bg-slate-900 p-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-medium">Edit Components</h2>
          <div className="flex items-center gap-3">
            <button className="text-xs text-slate-300 hover:text-slate-100" onClick={addComponent} type="button">
              + Add component
            </button>
            <button
              className="text-xs text-slate-300 hover:text-slate-100"
              onClick={() => revertMutation.mutate()}
              type="button"
            >
              Revert to estimate
            </button>
          </div>
        </div>
        <form onSubmit={submitRevision} className="mt-4 space-y-3">
          {components.map((component, index) => (
            <div key={component.component_id ?? `editor-component-${index}`} className="grid gap-3 md:grid-cols-3">
              <input
                className="rounded border border-slate-700 bg-slate-950 p-2 text-sm"
                placeholder="Food name"
                value={component.food_name}
                onChange={(event) => updateComponent(index, "food_name", event.target.value)}
              />
              <input
                className="rounded border border-slate-700 bg-slate-950 p-2 text-sm"
                placeholder="Quantity"
                type="number"
                value={component.quantity}
                onChange={(event) => updateComponent(index, "quantity", event.target.value)}
              />
              <input
                className="rounded border border-slate-700 bg-slate-950 p-2 text-sm"
                placeholder="Unit"
                value={component.unit}
                onChange={(event) => updateComponent(index, "unit", event.target.value)}
              />
            </div>
          ))}
          <button
            className="rounded bg-emerald-500 px-4 py-2 font-medium text-slate-900"
            type="submit"
            disabled={revisionMutation.isPending}
          >
            {revisionMutation.isPending ? "Saving..." : "Save Edits"}
          </button>
        </form>
      </div>

      {status === "needs_estimate" ? (
        <button
          className="rounded border border-slate-700 px-4 py-2 text-sm"
          onClick={() => retryMutation.mutate()}
        >
          Retry estimate
        </button>
      ) : null}

      <div className="rounded border border-slate-800 bg-slate-900 p-4">
        <h2 className="text-lg font-medium">Revision History</h2>
        {revisions.length ? (
          <ul className="mt-3 space-y-2 text-sm text-slate-300">
            {revisions.map((revision) => (
              <li key={revision.id} className="rounded border border-slate-800 p-3">
                <div className="text-xs text-slate-400">{new Date(revision.created_at).toLocaleString()}</div>
                <div className="text-xs">
                  Calories: {revision.payload.totals.calories.toFixed(0)} · Protein{" "}
                  {revision.payload.totals.protein.toFixed(0)} g · Carbs {revision.payload.totals.carbs.toFixed(0)} g ·
                  Fat {revision.payload.totals.fat.toFixed(0)} g
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <div className="mt-2 text-sm text-slate-400">No revisions yet.</div>
        )}
      </div>
    </div>
  );
}
