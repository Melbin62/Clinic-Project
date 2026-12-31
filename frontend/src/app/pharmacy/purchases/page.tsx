"use client";
import { FormEvent, useState } from "react";
import Table from "@/features/pharmacy/components/Table";
import { useList, useSend } from "@/features/pharmacy/hooks";
import { Medicine, Purchase, Supplier } from "@/features/pharmacy/types";
import { todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

const input = "rounded border bg-transparent p-2";
const blank = { medicine: "", batch_number: "", expiry_date: "", quantity: "", unit_cost: "" };

export default function PurchasesPage() {
  const suppliers = useList<Supplier>("/suppliers/");
  const medicines = useList<Medicine>("/medicines/");
  const purchases = useList<Purchase>("/purchases/");
  const create = useSend();
  const receive = useSend();
  const [head, setHead] = useState({ supplier: "", invoice_number: "", purchase_date: todayISO() });
  const [items, setItems] = useState([blank]);

  const set = (n: number, key: keyof typeof blank, value: string) =>
    setItems(items.map((item, i) => (i === n ? { ...item, [key]: value } : item)));

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    create.mutate({ url: "/purchases/", body: { ...head, items } }, {
      onSuccess: () => { setHead({ ...head, invoice_number: "" }); setItems([blank]); },
    });
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Purchases</h1>
      <form onSubmit={onSubmit} className="space-y-2 rounded border p-4">
        <div className="flex flex-wrap gap-2">
          <select className={input} required value={head.supplier} onChange={(e) => setHead({ ...head, supplier: e.target.value })}>
            <option value="" className="text-black">Supplier</option>
            {suppliers.data?.map((s) => <option key={s.id} value={s.id} className="text-black">{s.name}</option>)}
          </select>
          <input className={input} placeholder="Invoice number" required value={head.invoice_number} onChange={(e) => setHead({ ...head, invoice_number: e.target.value })} />
          <input className={input} type="date" required value={head.purchase_date} onChange={(e) => setHead({ ...head, purchase_date: e.target.value })} />
        </div>
        {items.map((item, n) => (
          <div key={n} className="flex flex-wrap items-end gap-2">
            <select className={input} required value={item.medicine} onChange={(e) => set(n, "medicine", e.target.value)}>
              <option value="" className="text-black">Medicine</option>
              {medicines.data?.map((m) => <option key={m.id} value={m.id} className="text-black">{m.name} {m.strength}</option>)}
            </select>
            <input className={input} placeholder="Batch" required value={item.batch_number} onChange={(e) => set(n, "batch_number", e.target.value)} />
            <label className="text-xs">Expiry<input className={`${input} block`} type="date" required value={item.expiry_date} onChange={(e) => set(n, "expiry_date", e.target.value)} /></label>
            <input className={`${input} w-24`} type="number" min={1} placeholder="Qty" required value={item.quantity} onChange={(e) => set(n, "quantity", e.target.value)} />
            <input className={`${input} w-28`} type="number" min={0} step="0.01" placeholder="Unit cost" required value={item.unit_cost} onChange={(e) => set(n, "unit_cost", e.target.value)} />
            {items.length > 1 && <button type="button" className="underline" onClick={() => setItems(items.filter((_, i) => i !== n))}>Remove</button>}
          </div>
        ))}
        <button type="button" className="rounded border px-3 py-1" onClick={() => setItems([...items, blank])}>Add line</button>{" "}
        <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={create.isPending}>Save purchase</button>
        {create.isError && <p className="text-sm text-red-500">{errorText(create.error)}</p>}
      </form>

      {receive.isError && <p className="text-sm text-red-500">{errorText(receive.error)}</p>}
      <Table head={["Invoice", "Supplier", "Date", "Total", "Status", ""]} rows={(purchases.data ?? []).map((p) => [
        p.invoice_number,
        suppliers.data?.find((s) => s.id === p.supplier)?.name ?? p.supplier,
        p.purchase_date, p.total_amount, p.status,
        p.status === "ordered" ? (
          <button key="r" className="rounded border px-3 py-1" disabled={receive.isPending}
            onClick={() => window.confirm("Mark as received and add to stock?") &&
              receive.mutate({ url: `/purchases/${p.id}/receive/` })}>Receive</button>
        ) : null,
      ])} />
    </div>
  );
}