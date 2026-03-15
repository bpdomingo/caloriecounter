import type { MealStatus } from "../api/types";

const statusStyles: Record<MealStatus, string> = {
  needs_estimate: "bg-amber-500/20 text-amber-200",
  estimating: "bg-blue-500/20 text-blue-200",
  estimated: "bg-emerald-500/20 text-emerald-200",
  edited: "bg-purple-500/20 text-purple-200"
};

export default function StatusBadge({ status }: { status: MealStatus }) {
  return (
    <span className={`rounded-full px-2 py-1 text-xs font-medium ${statusStyles[status]}`}>
      {status.replace("_", " ")}
    </span>
  );
}
