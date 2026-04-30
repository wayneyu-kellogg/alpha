import { getSupabase } from "./supabase";
import type { Price, Prediction } from "./types";

export async function getPrices(ticker: string, since: string): Promise<Price[]> {
  const { data, error } = await getSupabase()
    .from("prices")
    .select("ticker, date, close, high, low, open, volume")
    .eq("ticker", ticker)
    .gte("date", since)
    .order("date", { ascending: true });

  if (error) throw new Error(error.message);

  // Supabase returns NUMERIC columns as strings — coerce to numbers
  return (data ?? []).map((row: Record<string, unknown>) => ({
    ticker: row.ticker as string,
    date:   row.date as string,
    close:  parseFloat(row.close as string),
    high:   parseFloat(row.high as string),
    low:    parseFloat(row.low as string),
    open:   parseFloat(row.open as string),
    volume: Number(row.volume),
  }));
}

export async function getPredictions(ticker: string, since?: string): Promise<Prediction[]> {
  let query = getSupabase()
    .from("predictions")
    .select("*")
    .eq("ticker", ticker)
    .order("predicted_for_date", { ascending: false });

  if (since) query = query.gte("predicted_for_date", since);

  const { data, error } = await query;

  if (error) throw new Error(error.message);

  return (data ?? []).map((row: Record<string, unknown>) => ({
    ...(row as unknown as Prediction),
    predicted_close:    parseFloat(row.predicted_close as string),
    context_last_close: parseFloat(row.context_last_close as string),
    actual_close:       row.actual_close != null ? parseFloat(row.actual_close as string) : null,
    pct_error:          row.pct_error    != null ? parseFloat(row.pct_error as string)    : null,
  }));
}

export async function getAvailableTickers(): Promise<string[]> {
  const { data, error } = await getSupabase()
    .from("predictions")
    .select("ticker")
    .order("ticker");

  if (error) throw new Error(error.message);

  const seen = new Set<string>();
  return (data ?? [])
    .map((r: Record<string, unknown>) => r.ticker as string)
    .filter((t: string) => { if (seen.has(t)) return false; seen.add(t); return true; });
}
