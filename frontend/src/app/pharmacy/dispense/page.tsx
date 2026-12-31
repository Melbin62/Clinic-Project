"use client";
import { useState } from "react";
import { useList, useSend } from "@/features/pharmacy/hooks";
import { QueueRow, Stock } from "@/features/pharmacy/types";
import { errorText } from "@/lib/errors";

function Card({ row, stock, onDone }: { row: QueueRow; stock: Stock[]; onDone: (msg: string) => void }) {
  const [qty, setQty] = useState<Record<number, number>>({});
  const send = useSend();

  const lines = row.items
    .filter((i) => i.quantity_dispensed < i.quantity)
    .map((i) => {
      const remaining = i.quantity - i.quantity_dispensed;
      const available = stock.find((s) => s.id === i.medicine)?.stock ?? 0;
      return { ...i, remaining, available, value: qty[i.id] ?? Math.min(remaining, available) };
    });
  const chosen = lines.filter((l) => l.value > 0).map((l) => ({ item: l.id, quantity: l.value }));

  function dispense() {
    if (!window.confirm(`Dispense to ${row.patient_name}? This cannot be undone.`)) return;
    send.mutate(
      { url: `/pharmacy/prescriptions/${row.id}/dispense/`, body: { items: chosen } },
      { onSuccess: (r) => { setQty({}); onDone(`Bill ${r.bill_number}, total ${r.total}.`); } }
    );
  }

  return (
    <div className="space-y-2 rounded border p-4">
      <p className="font-semibold">{row.patient_name} <span className="text-sm opacity-70">Dr. {row.doctor_name}</span></p>
      {lines.map((l) => (
        <div key={l.id} className="flex flex-wrap items-center gap-3 text-sm">
          <span className="w-64">{l.medicine_name} ({l.dosage}, {l.frequency})</span>
          <span>Remaining {l.remaining}</span>
          <span className={l.available < l.remaining ? "text-red-500" : ""}>In stock {l.available}</span>
          <input className="w-24 rounded border bg-transparent p-1" type="number" min={0} max={l.remaining}
            value={l.value} onChange={(e) => setQty({ ...qty, [l.id]: Number(e.target.value) })} />
        </div>
      ))}
      {send.isError && <p className="text-sm text-red-500">{errorText(send.error)}</p>}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        disabled={!chosen.length || send.isPending} onClick={dispense}>Dispense</button>
    </div>
  );
}

export default function DispensePage() {
  const queue = useList<QueueRow>("/pharmacy/prescriptions/");
  const stock = useList<Stock>("/pharmacy/stock/");
  const [message, setMessage] = useState("");

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Prescriptions to dispense</h1>
      {message && <p className="rounded border border-green-600 p-3 text-sm">{message}</p>}
      {queue.isError && <p className="text-red-500">{errorText(queue.error)}</p>}
      {queue.data?.length === 0 && <p>No pending prescriptions.</p>}
      {stock.data && queue.data?.map((row) => (
        <Card key={row.id} row={row} stock={stock.data} onDone={setMessage} />
      ))}
    </div>
  );
}