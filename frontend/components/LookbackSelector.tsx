"use client";

export type Lookback = "1M" | "3M" | "6M" | "1Y" | "2Y";

const OPTIONS: Lookback[] = ["1M", "3M", "6M", "1Y", "2Y"];

interface Props {
  value: Lookback;
  onChange: (v: Lookback) => void;
}

export default function LookbackSelector({ value, onChange }: Props) {
  return (
    <div className="flex gap-1 bg-gray-800 p-1 rounded-lg">
      {OPTIONS.map((opt) => (
        <button
          key={opt}
          onClick={() => onChange(opt)}
          className={`px-3 py-1 text-sm rounded-md font-medium transition-colors ${
            value === opt
              ? "bg-blue-600 text-white"
              : "text-gray-400 hover:text-gray-200"
          }`}
        >
          {opt}
        </button>
      ))}
    </div>
  );
}
