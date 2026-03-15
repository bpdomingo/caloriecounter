const confidenceStyles: Record<string, string> = {
  high: "bg-emerald-500/20 text-emerald-200",
  medium: "bg-amber-500/20 text-amber-200",
  low: "bg-rose-500/20 text-rose-200"
};

export default function ConfidenceBadge({ tier }: { tier?: string | null }) {
  if (!tier) return null;
  const style = confidenceStyles[tier] ?? "bg-slate-700 text-slate-200";
  return (
    <span className={`rounded-full px-2 py-1 text-xs font-medium ${style}`}>
      {tier} confidence
    </span>
  );
}
