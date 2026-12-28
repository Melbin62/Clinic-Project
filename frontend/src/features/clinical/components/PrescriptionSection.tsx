"use client";
import { useState } from "react";
import { errorText } from "@/lib/errors";
import { useAddPrescription, useMedicines, usePrescription } from "../hooks";
import { Item } from "../types";

const input = "rounded border bg-transparent p-2";
const blank: Item = { medicine: 0, dosage: "", frequency: "", duration_days: 3, quantity: 1, instructions: "" };

export function PrescriptionView({ id }: { id: number }) {
  const prescription = usePrescription(id);
  return (
    <ul className="list-disc pl-5 text-sm">
      {prescription.data?.items.map((i, n) => (
        <li key={n}>{i.medicine_name}: {i.dosage}, {i.frequency}, {i.duration_days} days, qty {i.quantity}. {i.instructions}</li>
      ))}
    </ul>
  );
}

export default function PrescriptionForm({ noteId }: { noteId: number }) {
  const medicines = useMedicines();
  const add = useAddPrescription();
  const [items, setItems] = useState<Item[]>([blank]);

  const set = (n: number, key: keyof Item, value: string | number) =>
    setItems(items.map((item, i) => (i === n ? { ...item, [key]: value } : item)));

  return (
    <form className="space-y-2" onSubmit={(e) => { e.preventDefault(); add.mutate({ noteId, items }); }}>
      {items.map((item, n) => (
        <div key={n} className="flex flex-wrap gap-2">
          <select className={input} required value={item.medicine || ""} onChange={(e) => set(n, "medicine", Number(e.target.value))}>
            <option value="" className="text-black">Medicine</option>
            {medicines.data?.filter((m) => m.is_active).map((m) => (
              <option key={m.id} value={m.id} className="text-black">{m.name} {m.strength}</option>
            ))}
          </select>
          <input className={input} placeholder="Dosage (1 tablet)" required value={item.dosage} onChange={(e) => set(n, "dosage", e.target.value)} />
          <input className={input} placeholder="Frequency (1-0-1)" required value={item.frequency} onChange={(e) => set(n, "frequency", e.target.value)} />
          <label className="text-xs">Days<input className={`${input} block w-20`} type="number" min={1} required value={item.duration_days} onChange={(e) => set(n, "duration_days", Number(e.target.value))} /></label>
          <label className="text-xs">Qty<input className={`${input} block w-20`} type="number" min={1} required value={item.quantity} onChange={(e) => set(n, "quantity", Number(e.target.value))} /></label>
          <input className={input} placeholder="Instructions" value={item.instructions} onChange={(e) => set(n, "instructions", e.target.value)} />
          {items.length > 1 && <button type="button" className="underline" onClick={() => setItems(items.filter((_, i) => i !== n))}>Remove</button>}
        </div>
      ))}
      <button type="button" className="rounded border px-3 py-1" onClick={() => setItems([...items, blank])}>Add medicine</button>{" "}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={add.isPending}>Save prescription</button>
      {add.isError && <p className="text-sm text-red-500">{errorText(add.error)}</p>}
    </form>
  );
}