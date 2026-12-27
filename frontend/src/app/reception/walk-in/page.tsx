"use client";
import { useState } from "react";
import PatientPicker from "@/features/appointments/components/PatientPicker";
import DoctorPicker from "@/features/appointments/components/DoctorPicker";
import AppointmentTable from "@/features/appointments/components/AppointmentTable";
import { useQueue, useWalkIn } from "@/features/appointments/hooks";
import { Patient } from "@/features/patients/types";
import { errorText } from "@/lib/errors";

export default function WalkInPage() {
  const [patient, setPatient] = useState<Patient | null>(null);
  const [doctor, setDoctor] = useState("");
  const [reason, setReason] = useState("");
  const [done, setDone] = useState("");
  const walkIn = useWalkIn();
  const queue = useQueue();

  function onCreate() {
    if (!patient || !doctor) return;
    setDone("");
    walkIn.mutate({ patient: patient.id, doctor: Number(doctor), reason }, {
      onSuccess: (a) => {
        setDone(`Token ${a.token_number} for ${a.patient_name} (${a.doctor_name}).`);
        setPatient(null); setReason("");
      },
    });
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Walk-in</h1>
      {done && <p className="rounded border border-green-600 p-3 text-sm">{done}</p>}
      <div className="max-w-2xl space-y-3">
        <PatientPicker value={patient} onChange={setPatient} />
        <DoctorPicker value={doctor} onChange={setDoctor} />
        <input className="w-full rounded border bg-transparent p-2" placeholder="Reason for visit" maxLength={255}
          value={reason} onChange={(e) => setReason(e.target.value)} />
        {walkIn.isError && <p className="text-sm text-red-500">{errorText(walkIn.error)}</p>}
        <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
          disabled={!patient || !doctor || walkIn.isPending} onClick={onCreate}>Issue token</button>
      </div>

      <h2 className="text-lg font-semibold">Queue</h2>
      {queue.isError && <p className="text-red-500">{errorText(queue.error)}</p>}
      {queue.data && <AppointmentTable rows={queue.data} />}
    </div>
  );
}