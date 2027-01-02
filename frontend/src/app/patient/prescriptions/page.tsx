"use client";
import { useList } from "@/features/portal/hooks";
import { Item } from "@/features/clinical/types";
import { errorText } from "@/lib/errors";

type Prescription = { id: number; created_at: string; notes: string; items: Item[] };

export default function PrescriptionsPage() {
  const list = useList<Prescription>("/me/prescriptions/");
  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold">Prescriptions</h1>
      {list.isError && <p className="text-red-500">{errorText(list.error)}</p>}
      {list.data?.length === 0 && <p>No prescriptions yet.</p>}
      {list.data?.map((p) => (
        <div key={p.id} className="rounded border p-4 text-sm">
          <p className="font-semibold">{p.created_at.slice(0, 10)}</p>
          <ul className="list-disc pl-5">
            {p.items.map((i, n) => (
              <li key={n}>{i.medicine_name}: {i.dosage}, {i.frequency}, {i.duration_days} days. {i.instructions}</li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}