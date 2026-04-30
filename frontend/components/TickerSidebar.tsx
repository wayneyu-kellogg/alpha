"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

interface Props {
  tickers: string[];
}

export default function TickerSidebar({ tickers }: Props) {
  const pathname = usePathname();

  return (
    <aside className="w-20 shrink-0 bg-gray-950 border-r border-gray-800 flex flex-col items-center py-6 gap-1">
      <div className="text-blue-500 font-black text-lg mb-4 tracking-tight">α</div>
      {tickers.map((ticker) => {
        const active = pathname === `/dashboard/${ticker}`;
        return (
          <Link
            key={ticker}
            href={`/dashboard/${ticker}`}
            className={`w-14 py-2 rounded-lg text-center text-xs font-semibold transition-colors ${
              active
                ? "bg-blue-600 text-white"
                : "text-gray-500 hover:text-gray-200 hover:bg-gray-800"
            }`}
          >
            {ticker}
          </Link>
        );
      })}
    </aside>
  );
}
