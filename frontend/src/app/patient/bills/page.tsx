"use client";
import { Bill } from "@/features/billing/types";
import { saveFile, useList } from "@/features/portal/hooks";
import { errorText } from "@/lib/errors";

export default function BillsPage() {
  const bills = useList<Bill>("/me/bills/");
  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold">Bills</h1>
      {bills.isError && <p className="text-red-500">{errorText(bills.error)}</p>}
      {bills.data?.length === 0 && <p>No bills yet.</p>}
      {bills.data?.map((b) => (
        <div key={b.id} className="rounded border p-4 text-sm">
          <p className="font-semibold">{b.bill_number}, {b.created_at.slice(0, 10)}</p>
          <p>Total Rs. {b.total}, balance Rs. {b.balance}, {b.status.replace("_", " ")}</p>
          {b.payments.length > 0 && (
            <button className="underline" onClick={() => saveFile(`/me/bills/${b.id}/receipt/`, b.bill_number)}>
              Download receipt
            </button>
          )}
        </div>
      ))}
    </div>
  );
}