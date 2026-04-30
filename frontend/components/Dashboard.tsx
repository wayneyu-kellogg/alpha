"use client";

import { useEffect, useState } from "react";
import { getPrices, getPredictions } from "@/lib/queries";
import type { Price, Prediction } from "@/lib/types";
import type { Lookback } from "./LookbackSelector";
import MetricCards from "./MetricCards";
import PriceChart from "./PriceChart";
import PredictionsTable from "./PredictionsTable";
import LookbackSelector from "./LookbackSelector";
import TickerSidebar from "./TickerSidebar";

const LOOKBACK_MONTHS: Record<Lookback, number> = {
  "1M": 1,
  "3M": 3,
  "6M": 6,
  "1Y": 12,
  "2Y": 24,
};

function sinceDate(months: number): string {
  const d = new Date();
  d.setMonth(d.getMonth() - months);
  return d.toISOString().slice(0, 10);
}

interface Props {
  ticker: string;
  availableTickers: string[];
}

export default function Dashboard({ ticker, availableTickers }: Props) {
  const [lookback, setLookback] = useState<Lookback>("2Y");
  const [prices, setPrices] = useState<Price[]>([]);
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const since = sinceDate(LOOKBACK_MONTHS[lookback]);

  useEffect(() => {
    setLoading(true);
    setError(null);
    Promise.all([getPrices(ticker, since), getPredictions(ticker, since)])
      .then(([p, preds]) => {
        setPrices(p);
        setPredictions(preds);
      })
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [ticker, since]);

  return (
    <div className="flex h-screen bg-gray-950 text-gray-100">
      <TickerSidebar tickers={availableTickers} />

      <main className="flex-1 overflow-y-auto">
        <div className="max-w-6xl mx-auto px-6 py-6 space-y-6">
          {/* Header */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-100">{ticker}</h1>
              <p className="text-sm text-gray-500 mt-0.5">
                AI price predictions · Google TimesFM
              </p>
            </div>
            <LookbackSelector value={lookback} onChange={setLookback} />
          </div>

          {error && (
            <div className="rounded-lg bg-red-950 border border-red-800 px-4 py-3 text-red-300 text-sm">
              {error}
            </div>
          )}

          <MetricCards prices={prices} predictions={predictions} />

          {loading ? (
            <div className="rounded-xl bg-gray-900 border border-gray-800 h-96 flex items-center justify-center">
              <div className="text-gray-600 text-sm animate-pulse">Loading chart…</div>
            </div>
          ) : (
            <PriceChart prices={prices} predictions={predictions} />
          )}

          <PredictionsTable predictions={predictions} />
        </div>
      </main>
    </div>
  );
}
