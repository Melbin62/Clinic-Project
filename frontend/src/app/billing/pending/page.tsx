"use client";
import BillCard from "@/features/billing/components/BillCard";
import { useList } from "@/features/billing/hooks";
import { Bill } from "@/features/billing/types";
import { errorText } from "@/lib/errors";

export default function PendingPage() {
  const pending = useList<Bill>("/bills/?status=pending");
  const partial = useList<Bill>("/bills/?status=partially_paid");
  const bills = [...(pending.data ?? []), ...(partial.data ?? [])];
  const error = pending.error ?? partial.error;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Pending bills</h1>
      {error && <p className="text-red-500">{errorText(error)}</p>}
      {pending.data && partial.data && bills.length === 0 && <p>No pending bills.</p>}
      {bills.map((b) => <BillCard key={b.id} bill={b} />)}
    </div>
  );
}