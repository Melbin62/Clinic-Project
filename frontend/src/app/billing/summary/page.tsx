"use client";
import { useState } from "react";
import { useGet } from "@/features/billing/hooks";
import { Summary } from "@/features/billing/types";
import Table from "@/features/pharmacy/components/Table";
import { todayISO } from "@/lib/dates";

export default function SummaryPage() {
  const [date, setDate] = useState(todayISO());
  const summary = useGet<Summary>(`/billing/daily-summary/?date=${date}`);

  return (
    <div className="max-w-2xl space-y-4">
      <h1 className="text-2xl font-bold">Daily cash summary</h1>
      <input className="rounded border bg-transparent p-2" type="date" value={date}
        onChange={(e) => e.target.value && setDate(e.target.value)} />
      {summary.data && (
        <>
          <Table head={["Method", "Collected", "Refunded", "Net"]}
            rows={Object.entries(summary.data.methods).map(([m, v]) => [m.toUpperCase(), v.collected, v.refunded, v.net])} />
          <p className="text-lg font-semibold">Net total: Rs. {summary.data.net_total}</p>
        </>
      )}
    </div>
  );
}