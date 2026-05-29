export default function ScoreGauge({ score, label }) {
  const rounded = Math.round(score || 0);

  return (
    <div>
      <div className="mb-2 flex items-end justify-between">
        <span className="text-sm font-semibold text-slate-500">{label}</span>
        <span className="text-4xl font-black text-indigo-600">{rounded}%</span>
      </div>
      <div className="h-4 overflow-hidden rounded-full bg-slate-200">
        <div
          className="h-full rounded-full bg-indigo-600 transition-all"
          style={{ width: `${Math.min(rounded, 100)}%` }}
        />
      </div>
    </div>
  );
}
