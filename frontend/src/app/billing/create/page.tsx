"use client";
import { FormEvent, useState } from "react";
import { Appointment } from "@/features/appointments/types";
import BillCard from "@/features/billing/components/BillCard";
import { useGet, useList, useSend } from "@/features/billing/hooks";
import { Bill } from "@/features/billing/types";
import { todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

const input = "rounded border bg-transparent p-2";
const blank = { item_type: "test", description: "", quantity: "1", unit_price: "" };

export default function CreateBillPage() {
  const [date, setDate] = useState(todayISO());
  const [appointment, setAppointment] = useState("");
  const [consultation, setConsultation] = useState(true);
  const [items, setItems] = useState<(typeof blank)[]>([]);
  const [discount, setDiscount] = useState("0");
  const [billId, setBillId] = useState<number | null>(null);
  const appointments = useList<Appointment>(`/appointments/?date=${date}`);
  const bill = useGet<Bill>(`/bills/${billId}/`, !!billId);
  const create = useSend();

  const set = (n: number, key: keyof typeof blank, value: string) =>
    setItems(items.map((item, i) => (i === n ? { ...item, [key]: value } : item)));

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    create.mutate(
      { url: "/bills/", body: { appointment, include_consultation: consultation, items, discount } },
      { onSuccess: (b: Bill) => { setBillId(b.id); setAppointment(""); setItems([]); setDiscount("0"); } }
    );
  }

  return (
    <div className="max-w-3xl space-y-4">
      <h1 className="text-2xl font-bold">Create bill</h1>
      <form onSubmit={onSubmit} className="space-y-3">
        <div className="flex flex-wrap gap-2">
          <input className={input} type="date" value={date}
            onChange={(e) => { setDate(e.target.value); setAppointment(""); }} />
          <select className={input} required value={appointment}
            onChange={(e) => { setAppointment(e.target.value); setBillId(null); }}>
            <option value="" className="text-black">Select patient visit</option>
            {appointments.data
              ?.filter((a) => ["checked_in", "in_consultation", "completed"].includes(a.status))
              .map((a) => (
                <option key={a.id} value={a.id} className="text-black">
                  {a.patient_name} ({a.patient_code}), {a.doctor_name}
                </option>
              ))}
          </select>
        </div>
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={consultation} onChange={(e) => setConsultation(e.target.checked)} />
          Include consultation fee
        </label>
        {items.map((item, n) => (
          <div key={n} className="flex flex-wrap gap-2">
            <select className={input} value={item.item_type} onChange={(e) => set(n, "item_type", e.target.value)}>
              <option value="test" className="text-black">Test</option>
              <option value="procedure" className="text-black">Procedure</option>
            </select>
            <input className={input} placeholder="Description" required value={item.description} onChange={(e) => set(n, "description", e.target.value)} />
            <input className={`${input} w-20`} type="number" min={1} required value={item.quantity} onChange={(e) => set(n, "quantity", e.target.value)} />
            <input className={`${input} w-28`} type="number" min={0} step="0.01" placeholder="Price" required value={item.unit_price} onChange={(e) => set(n, "unit_price", e.target.value)} />
            <button type="button" className="underline" onClick={() => setItems(items.filter((_, i) => i !== n))}>Remove</button>
          </div>
        ))}
        <button type="button" className="rounded border px-3 py-1" onClick={() => setItems([...items, blank])}>Add test or procedure</button>
        <label className="block text-sm">Discount (Rs.){" "}
          <input className={`${input} w-28`} type="number" min={0} step="0.01" required value={discount} onChange={(e) => setDiscount(e.target.value)} />
        </label>
        {create.isError && <p className="text-sm text-red-500">{errorText(create.error)}</p>}
        <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={create.isPending}>Create bill</button>
      </form>
      {bill.data && billId && <BillCard key={bill.data.id} bill={bill.data} />}
    </div>
  );
}