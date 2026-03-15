import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { getWeeklyTrends } from "../api/client";
import { addDays, formatDate } from "../lib/date";

export default function TrendsPage() {
  const [weekStart, setWeekStart] = useState(() => {
    const today = new Date();
    const day = today.getDay();
    const diff = today.getDate() - day;
    return new Date(today.setDate(diff));
  });

  const weekKey = useMemo(() => formatDate(weekStart), [weekStart]);
  const trendsQuery = useQuery({
    queryKey: ["trends", weekKey],
    queryFn: () => getWeeklyTrends(weekKey)
  });

  const dailyData = trendsQuery.data?.daily ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Weekly Trends</h1>
        <div className="flex items-center gap-2">
          <button className="rounded border border-slate-700 px-3 py-1 text-sm" onClick={() => setWeekStart(addDays(weekStart, -7))}>
            Prev week
          </button>
          <span className="text-sm text-slate-300">{weekKey}</span>
          <button className="rounded border border-slate-700 px-3 py-1 text-sm" onClick={() => setWeekStart(addDays(weekStart, 7))}>
            Next week
          </button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Weekly Averages</h2>
          <div className="mt-2 text-sm">
            <div>Calories: {trendsQuery.data?.averages.calories.toFixed(0) ?? "--"}</div>
            <div>Protein: {trendsQuery.data?.averages.protein.toFixed(0) ?? "--"} g</div>
            <div>Carbs: {trendsQuery.data?.averages.carbs.toFixed(0) ?? "--"} g</div>
            <div>Fat: {trendsQuery.data?.averages.fat.toFixed(0) ?? "--"} g</div>
          </div>
        </div>
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Macro Split</h2>
          <div className="mt-2 text-sm">
            <div>Protein: {((trendsQuery.data?.macro_split.protein ?? 0) * 100).toFixed(0)}%</div>
            <div>Carbs: {((trendsQuery.data?.macro_split.carbs ?? 0) * 100).toFixed(0)}%</div>
            <div>Fat: {((trendsQuery.data?.macro_split.fat ?? 0) * 100).toFixed(0)}%</div>
          </div>
        </div>
        <div className="rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-sm font-semibold text-slate-300">Streak</h2>
          <div className="mt-2 text-3xl font-semibold">{trendsQuery.data?.streak ?? 0} days</div>
        </div>
      </div>

      <div className="rounded border border-slate-800 bg-slate-900 p-4">
        <h2 className="text-lg font-medium">Calories by Day</h2>
        <div className="mt-4 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dailyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip />
              <Legend />
              <Bar dataKey="totals.calories" name="Calories" fill="#34d399" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded border border-slate-800 bg-slate-900 p-4">
        <h2 className="text-lg font-medium">Macros by Day</h2>
        <div className="mt-4 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={dailyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="totals.protein" name="Protein" stroke="#60a5fa" />
              <Line type="monotone" dataKey="totals.carbs" name="Carbs" stroke="#f59e0b" />
              <Line type="monotone" dataKey="totals.fat" name="Fat" stroke="#f472b6" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
