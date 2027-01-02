"use client";
import { useState } from "react";
import BillCard from "@/features/billing/components/BillCard";
import { useList } from "@/features/billing/hooks";
import { Bill } from "@/features/billing/types";
import { todayISO } from "@/lib/dates";

export default function ReceiptsPage() {
  const [date, setDate] = useState(todayISO());
  const bills = useList<Bill>(`/bills/?date=${date}`);
  const paid = bills.data?.filter((b) => b.payments.length > 0) ?? [];

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Receipts</h1>
      <label className="block text-sm">Bill date{" "}
        <input className="rounded border bg-transparent p-2" type="date" value={date}
          onChange={(e) => e.target.value && setDate(e.target.value)} />
      </label>
      {bills.data && paid.length === 0 && <p>No receipts for bills made on this date.</p>}
      {paid.map((b) => <BillCard key={b.id} bill={b} />)}
    </div>
  );
}