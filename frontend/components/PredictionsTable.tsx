"use client";

import type { Prediction } from "@/lib/types";

function DirectionBadge({ val }: { val: 0 | 1 | null }) {
  if (val === 1) return <span className="text-green-400 font-bold">✓</span>;
  if (val === 0) return <span className="text-red-400 font-bold">✗</span>;
  return <span className="text-gray-600">—</span>;
}

interface Props {
  predictions: Prediction[];
}

export default function PredictionsTable({ predictions }: Props) {
  return (
    <div className="rounded-xl bg-gray-900 border border-gray-800 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-800">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-widest">
          Predictions
        </h2>
      </div>
      <div className="overflow-x-auto max-h-72 overflow-y-auto">
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-gray-800/90 backdrop-blur text-gray-400 uppercase text-xs">
            <tr>
              <th className="px-4 py-3 text-left">Date</th>
              <th className="px-4 py-3 text-right">Predicted</th>
              <th className="px-4 py-3 text-right">Actual</th>
              <th className="px-4 py-3 text-right">Error %</th>
              <th className="px-4 py-3 text-center">Direction</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {predictions.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-gray-600">
                  No predictions yet
                </td>
              </tr>
            )}
            {predictions.map((row) => (
              <tr key={row.id} className="hover:bg-gray-800/40 transition-colors">
                <td className="px-4 py-2.5 text-gray-300 tabular-nums">
                  {row.predicted_for_date}
                </td>
                <td className="px-4 py-2.5 text-right font-mono text-gray-200">
                  ${row.predicted_close.toFixed(2)}
                </td>
                <td className="px-4 py-2.5 text-right font-mono text-gray-400">
                  {row.actual_close != null ? `$${row.actual_close.toFixed(2)}` : "—"}
                </td>
                <td className="px-4 py-2.5 text-right font-mono">
                  {row.pct_error != null ? (
                    <span
                      className={
                        Math.abs(row.pct_error) < 2 ? "text-green-400" : "text-red-400"
                      }
                    >
                      {row.pct_error > 0 ? "+" : ""}
                      {row.pct_error.toFixed(2)}%
                    </span>
                  ) : (
                    <span className="text-gray-600">—</span>
                  )}
                </td>
                <td className="px-4 py-2.5 text-center">
                  <DirectionBadge val={row.direction_correct} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
