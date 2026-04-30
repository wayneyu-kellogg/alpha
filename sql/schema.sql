-- Alpha stock prediction schema for Supabase
-- Run this once in the Supabase SQL Editor before first use.

CREATE TABLE IF NOT EXISTS public.prices (
    ticker  TEXT          NOT NULL,
    date    DATE          NOT NULL,
    close   NUMERIC(12,4) NOT NULL,
    high    NUMERIC(12,4),
    low     NUMERIC(12,4),
    open    NUMERIC(12,4),
    volume  BIGINT,
    PRIMARY KEY (ticker, date)
);

CREATE TABLE IF NOT EXISTS public.predictions (
    id                  BIGSERIAL     PRIMARY KEY,
    ticker              TEXT          NOT NULL,
    run_date            DATE          NOT NULL,
    context_end_date    DATE          NOT NULL,
    predicted_for_date  DATE          NOT NULL,
    predicted_close     NUMERIC(12,4) NOT NULL,
    context_last_close  NUMERIC(12,4) NOT NULL,
    actual_close        NUMERIC(12,4),
    pct_error           NUMERIC(10,6),
    direction_correct   SMALLINT,
    UNIQUE (ticker, predicted_for_date)
);

CREATE INDEX IF NOT EXISTS idx_prices_ticker_date
    ON public.prices (ticker, date DESC);

CREATE INDEX IF NOT EXISTS idx_predictions_ticker_date
    ON public.predictions (ticker, predicted_for_date DESC);

-- Row Level Security: public read, service-role write
ALTER TABLE public.prices       ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.predictions  ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Public read prices"
    ON public.prices FOR SELECT TO anon USING (true);

CREATE POLICY "Public read predictions"
    ON public.predictions FOR SELECT TO anon USING (true);

CREATE POLICY "Service write prices"
    ON public.prices FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "Service write predictions"
    ON public.predictions FOR ALL TO service_role USING (true) WITH CHECK (true);
