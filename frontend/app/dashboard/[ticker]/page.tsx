import Dashboard from "@/components/Dashboard";
import { TICKERS } from "@/lib/config";

interface PageProps {
  params: Promise<{ ticker: string }>;
}

export default async function DashboardPage({ params }: PageProps) {
  const { ticker } = await params;

  return (
    <Dashboard
      ticker={ticker.toUpperCase()}
      availableTickers={TICKERS}
    />
  );
}
