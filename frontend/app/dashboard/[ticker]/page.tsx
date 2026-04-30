import Dashboard from "@/components/Dashboard";

async function getAvailableTickers(): Promise<string[]> {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

  if (!url || !key) return [];

  try {
    const res = await fetch(
      `${url}/rest/v1/predictions?select=ticker&order=ticker`,
      {
        headers: {
          apikey: key,
          Authorization: `Bearer ${key}`,
        },
        next: { revalidate: 3600 },
      }
    );
    const data: Array<{ ticker: string }> = await res.json();
    const seen = new Set<string>();
    return data
      .map((r) => r.ticker)
      .filter((t) => { if (seen.has(t)) return false; seen.add(t); return true; });
  } catch {
    return [];
  }
}

interface PageProps {
  params: Promise<{ ticker: string }>;
}

export default async function DashboardPage({ params }: PageProps) {
  const { ticker } = await params;
  const availableTickers = await getAvailableTickers();

  return (
    <Dashboard
      ticker={ticker.toUpperCase()}
      availableTickers={availableTickers.length > 0 ? availableTickers : [ticker.toUpperCase()]}
    />
  );
}
