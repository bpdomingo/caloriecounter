import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { setActiveGoal, updateProfile } from "../api/client";

export default function OnboardingPage() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [age, setAge] = useState<number | "">("");
  const [activity, setActivity] = useState("");
  const [calories, setCalories] = useState<number | "">("");
  const [protein, setProtein] = useState<number | "">("");
  const [carbs, setCarbs] = useState<number | "">("");
  const [fat, setFat] = useState<number | "">("");
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    try {
      await updateProfile({
        name: name || undefined,
        age: age === "" ? undefined : Number(age),
        activity_level: activity || undefined
      });
      if (calories !== "" && protein !== "" && carbs !== "" && fat !== "") {
        await setActiveGoal({
          calories_target: Number(calories),
          protein_target_g: Number(protein),
          carbs_target_g: Number(carbs),
          fat_target_g: Number(fat)
        });
      }
      navigate("/journal");
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Onboarding</h1>
      {error ? <div className="rounded bg-rose-500/20 p-3 text-sm text-rose-200">{error}</div> : null}
      <form onSubmit={handleSubmit} className="grid gap-6 md:grid-cols-2">
        <div className="space-y-3 rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-lg font-medium">Profile</h2>
          <label className="block text-sm">
            Name
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </label>
          <label className="block text-sm">
            Age
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="number"
              value={age}
              onChange={(event) => setAge(event.target.value === "" ? "" : Number(event.target.value))}
            />
          </label>
          <label className="block text-sm">
            Activity Level
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              value={activity}
              onChange={(event) => setActivity(event.target.value)}
            />
          </label>
        </div>
        <div className="space-y-3 rounded border border-slate-800 bg-slate-900 p-4">
          <h2 className="text-lg font-medium">Daily Targets</h2>
          <label className="block text-sm">
            Calories
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="number"
              value={calories}
              onChange={(event) => setCalories(event.target.value === "" ? "" : Number(event.target.value))}
            />
          </label>
          <label className="block text-sm">
            Protein (g)
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="number"
              value={protein}
              onChange={(event) => setProtein(event.target.value === "" ? "" : Number(event.target.value))}
            />
          </label>
          <label className="block text-sm">
            Carbs (g)
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="number"
              value={carbs}
              onChange={(event) => setCarbs(event.target.value === "" ? "" : Number(event.target.value))}
            />
          </label>
          <label className="block text-sm">
            Fat (g)
            <input
              className="mt-1 w-full rounded border border-slate-700 bg-slate-950 p-2"
              type="number"
              value={fat}
              onChange={(event) => setFat(event.target.value === "" ? "" : Number(event.target.value))}
            />
          </label>
        </div>
        <div className="md:col-span-2">
          <button className="rounded bg-emerald-500 px-4 py-2 font-medium text-slate-900" type="submit">
            Save and Continue
          </button>
        </div>
      </form>
    </div>
  );
}
