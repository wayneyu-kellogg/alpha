"use client";

import type { Price, Prediction } from "@/lib/types";

interface CardProps {
  label: string;
  value: string;
  sub?: string;
  subColor?: string;
}

function Card({ label, value, sub, subColor = "text-gray-400" }: CardProps) {
  return (
    <div className="rounded-xl bg-gray-900 border border-gray-800 p-4 flex flex-col gap-1">
      <span className="text-xs text-gray-500 uppercase tracking-widest">{label}</span>
      <span className="text-2xl font-bold text-gray-100 tabular-nums">{value}</span>
      {sub && <span className={`text-xs ${subColor}`}>{sub}</span>}
    </div>
  );
}

interface Props {
  prices: Price[];
  predictions: Prediction[];
}

export default function MetricCards({ prices, predictions }: Props) {
  const lastClose = prices.at(-1)?.close ?? null;
  const prevClose = prices.at(-2)?.close ?? null;
  const pctChange =
    lastClose && prevClose ? ((lastClose - prevClose) / prevClose) * 100 : null;

  const latestPred = predictions[0] ?? null;

  const resolved = predictions.filter(
    (p) => p.actual_close != null && p.pct_error != null
  );
  const mape =
    resolved.length > 0
      ? resolved.reduce((s, p) => s + Math.abs(p.pct_error!), 0) / resolved.length
      : null;
  const dirCorrect = resolved.filter((p) => p.direction_correct === 1).length;
  const dirAcc =
    resolved.length > 0 ? (dirCorrect / resolved.length) * 100 : null;

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      <Card
        label="Last Close"
        value={lastClose != null ? `$${lastClose.toFixed(2)}` : "—"}
        sub={
          pctChange != null
            ? `${pctChange >= 0 ? "+" : ""}${pctChange.toFixed(2)}% prev day`
            : undefined
        }
        subColor={
          pctChange == null ? "text-gray-400" : pctChange >= 0 ? "text-green-400" : "text-red-400"
        }
      />
      <Card
        label="Next Predicted"
        value={latestPred ? `$${latestPred.predicted_close.toFixed(2)}` : "—"}
        sub={latestPred ? `for ${latestPred.predicted_for_date}` : undefined}
      />
      <Card
        label="MAPE"
        value={mape != null ? `${mape.toFixed(2)}%` : "—"}
        sub={resolved.length > 0 ? `over ${resolved.length} predictions` : "no data yet"}
      />
      <Card
        label="Direction Accuracy"
        value={dirAcc != null ? `${dirAcc.toFixed(1)}%` : "—"}
        sub={
          resolved.length > 0
            ? `${dirCorrect} / ${resolved.length} correct`
            : undefined
        }
        subColor={dirAcc == null ? "text-gray-400" : dirAcc >= 50 ? "text-green-400" : "text-red-400"}
      />
    </div>
  );
}
