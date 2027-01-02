"use client";
import { FormEvent, useState } from "react";
import PermissionGate from "@/components/PermissionGate";
import Table from "@/features/pharmacy/components/Table";
import { errorText } from "@/lib/errors";
import { useList, useSend } from "../hooks";
import { Payment } from "../types";

const input = "rounded border bg-transparent p-2";

export default function Payments() {
  const payments = useList<Payment>("/payments/");
  const send = useSend();
  const [selected, setSelected] = useState<Payment | null>(null);
  const [amount, setAmount] = useState("");
  const [reason, setReason] = useState("");

  function onRefund(e: FormEvent) {
    e.preventDefault();
    if (!selected || !window.confirm(`Refund Rs. ${amount}? This cannot be undone.`)) return;
    send.mutate({ url: `/payments/${selected.id}/refund/`, body: { amount, reason } },
      { onSuccess: () => { setSelected(null); setAmount(""); setReason(""); } });
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Payments</h1>
      {payments.isError && <p className="text-red-500">{errorText(payments.error)}</p>}
      {selected && (
        <form onSubmit={onRefund} className="flex flex-wrap gap-2 rounded border p-3">
          <span className="w-full text-sm">Refund for {selected.bill_number}</span>
          <input className={input} type="number" min="0.01" step="0.01" placeholder="Amount" required
            value={amount} onChange={(e) => setAmount(e.target.value)} />
          <input className={input} placeholder="Reason" required maxLength={255}
            value={reason} onChange={(e) => setReason(e.target.value)} />
          <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={send.isPending}>Refund</button>
          <button type="button" className="underline" onClick={() => setSelected(null)}>Close</button>
          {send.isError && <p className="w-full text-sm text-red-500">{errorText(send.error)}</p>}
        </form>
      )}
      <Table head={["Bill", "Date", "Amount", "Method", "Refunded", ""]} rows={(payments.data ?? []).map((p) => [
        p.bill_number, new Date(p.paid_at).toLocaleString(), p.amount, p.method, p.refunded,
        Number(p.refunded) < Number(p.amount) ? (
          <PermissionGate key="r" permission="billing.approve_refund">
            <button className="underline" onClick={() => setSelected(p)}>Refund</button>
          </PermissionGate>
        ) : null,
      ])} />
    </div>
  );
}