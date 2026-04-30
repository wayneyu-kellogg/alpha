export interface Price {
  ticker: string;
  date: string;       // "YYYY-MM-DD"
  close: number;
  high: number;
  low: number;
  open: number;
  volume: number;
}

export interface Prediction {
  id: number;
  ticker: string;
  run_date: string;
  context_end_date: string;
  predicted_for_date: string;
  predicted_close: number;
  context_last_close: number;
  actual_close: number | null;
  pct_error: number | null;
  direction_correct: 0 | 1 | null;
}
