"use client";
import { FormEvent, useState } from "react";
import { useParams } from "next/navigation";
import VitalsTable from "@/features/clinical/components/VitalsTable";
import { useAddVitals, useAppointment } from "@/features/clinical/hooks";
import { errorText } from "@/lib/errors";

const FIELDS = [["bp_systolic", "BP systolic"], ["bp_diastolic", "BP diastolic"], ["pulse", "Pulse"],
  ["temperature", "Temperature °F"], ["weight_kg", "Weight kg"], ["height_cm", "Height cm"], ["spo2", "SpO2 %"]];

export default function VitalsPage() {
  const id = Number(useParams<{ id: string }>().id);
  const appointment = useAppointment(id);
  const add = useAddVitals();
  const [f, setF] = useState<Record<string, string>>({});

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    const body = Object.fromEntries(Object.entries(f).filter(([, v]) => v !== ""));
    add.mutate({ id, body }, { onSuccess: () => setF({}) });
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Vitals: {appointment.data?.patient_name}</h1>
      <form onSubmit={onSubmit} className="grid max-w-xl grid-cols-2 gap-2">
        {FIELDS.map(([key, label]) => (
          <label key={key} className="text-sm">{label}
            <input className="block w-full rounded border bg-transparent p-2" type="number" step="0.1"
              value={f[key] ?? ""} onChange={(e) => setF({ ...f, [key]: e.target.value })} />
          </label>
        ))}
        {add.isError && <p className="col-span-2 text-sm text-red-500">{errorText(add.error)}</p>}
        <button className="col-span-2 rounded bg-blue-600 p-2 text-white">Save vitals</button>
      </form>
      <VitalsTable appointmentId={id} />
    </div>
  );
}