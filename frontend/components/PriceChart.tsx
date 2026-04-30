"use client";

import {
  ComposedChart,
  Area,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
  Legend,
} from "recharts";
import type { Price, Prediction } from "@/lib/types";

interface Props {
  prices: Price[];
  predictions: Prediction[];
}

interface ChartPoint {
  date: string;
  close: number | null;
  predicted: number | null;
  pendingClose: number | null;   // last actual + pending prediction bridge
  pendingPred: number | null;
  dotColor?: string;
}

const CustomDot = (props: {
  cx?: number;
  cy?: number;
  payload?: ChartPoint;
}) => {
  const { cx, cy, payload } = props;
  if (cx == null || cy == null || payload?.predicted == null) return null;

  const color = payload.dotColor ?? "#f97316";
  return (
    <g>
      <polygon
        points={`${cx},${cy - 7} ${cx + 6},${cy + 4} ${cx - 6},${cy + 4}`}
        fill={color}
        stroke="rgba(255,255,255,0.4)"
        strokeWidth={1}
        transform={`rotate(180 ${cx} ${cy})`}
      />
    </g>
  );
};

const CustomTooltip = ({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: Array<{ value: number; name: string; color: string }>;
  label?: string;
}) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-lg bg-gray-800 border border-gray-700 px-3 py-2 text-sm shadow-xl">
      <p className="text-gray-400 mb-1">{label}</p>
      {payload.map((entry) =>
        entry.value != null ? (
          <p key={entry.name} style={{ color: entry.color }} className="font-mono">
            {entry.name}: ${Number(entry.value).toFixed(2)}
          </p>
        ) : null
      )}
    </div>
  );
};

export default function PriceChart({ prices, predictions }: Props) {
  // Build a date-keyed map of close prices
  const priceMap = new Map(prices.map((p) => [p.date, p.close]));

  // Resolved predictions keyed by date
  const resolvedMap = new Map(
    predictions
      .filter((p) => p.actual_close != null)
      .map((p) => [
        p.predicted_for_date,
        { value: p.predicted_close, correct: p.direction_correct },
      ])
  );

  // Pending prediction (most recent one without actual)
  const pending = predictions
    .filter((p) => p.actual_close == null)
    .sort((a, b) => a.predicted_for_date.localeCompare(b.predicted_for_date))
    .at(0);

  // Collect all dates
  const allDates = Array.from(
    new Set([
      ...prices.map((p) => p.date),
      ...predictions.map((p) => p.predicted_for_date),
    ])
  ).sort();

  const lastPriceDate = prices.at(-1)?.date;
  const lastPriceClose = prices.at(-1)?.close ?? null;

  const data: ChartPoint[] = allDates.map((date) => {
    const close = priceMap.get(date) ?? null;
    const resolved = resolvedMap.get(date);
    const isPending = pending?.predicted_for_date === date;

    let predicted: number | null = null;
    let dotColor: string | undefined;

    if (resolved) {
      predicted = resolved.value;
      dotColor = resolved.correct === 1 ? "#22c55e" : "#ef4444";
    } else if (isPending) {
      predicted = pending!.predicted_close;
      dotColor = "#f97316";
    }

    // Bridge line: connect last actual close to the pending prediction
    const pendingClose =
      date === lastPriceDate && pending ? lastPriceClose : null;
    const pendingPred =
      date === pending?.predicted_for_date ? pending.predicted_close : null;

    return { date, close, predicted, pendingClose, pendingPred, dotColor };
  });

  return (
    <div className="rounded-xl bg-gray-900 border border-gray-800 p-4">
      <ResponsiveContainer width="100%" height={400}>
        <ComposedChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="blueGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.25} />
              <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
            </linearGradient>
          </defs>

          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />

          <XAxis
            dataKey="date"
            tick={{ fill: "#6b7280", fontSize: 11 }}
            tickFormatter={(d: string) => d.slice(5)}
            minTickGap={30}
          />
          <YAxis
            tick={{ fill: "#6b7280", fontSize: 11 }}
            tickFormatter={(v: number) => `$${v.toFixed(0)}`}
            domain={["auto", "auto"]}
            width={60}
          />

          <Tooltip content={<CustomTooltip />} />

          <Legend
            wrapperStyle={{ fontSize: 12, color: "#9ca3af", paddingTop: 8 }}
          />

          {/* Historical close — blue area */}
          <Area
            type="monotone"
            dataKey="close"
            name="Close"
            stroke="#3b82f6"
            strokeWidth={2}
            fill="url(#blueGrad)"
            dot={false}
            activeDot={{ r: 4, fill: "#3b82f6" }}
            connectNulls={false}
          />

          {/* Prediction markers (resolved + pending) */}
          <Line
            type="monotone"
            dataKey="predicted"
            name="Predicted"
            stroke="transparent"
            dot={<CustomDot />}
            activeDot={false}
            legendType="diamond"
            connectNulls={false}
          />

          {/* Dashed bridge: last actual close → pending prediction */}
          <Line
            type="monotone"
            dataKey="pendingClose"
            stroke="#f97316"
            strokeWidth={1.5}
            strokeDasharray="5 4"
            dot={false}
            activeDot={false}
            legendType="none"
            name=""
          />
          <Line
            type="monotone"
            dataKey="pendingPred"
            stroke="#f97316"
            strokeWidth={1.5}
            strokeDasharray="5 4"
            dot={false}
            activeDot={false}
            legendType="none"
            name=""
          />
        </ComposedChart>
      </ResponsiveContainer>

      <div className="flex gap-4 mt-2 text-xs text-gray-500 justify-end">
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-full bg-green-500" /> Correct direction
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-full bg-red-500" /> Wrong direction
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-full bg-orange-400" /> Pending
        </span>
      </div>
    </div>
  );
}
