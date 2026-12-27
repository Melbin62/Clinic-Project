"use client";
import { useState } from "react";
import PatientPicker from "@/features/appointments/components/PatientPicker";
import DoctorPicker from "@/features/appointments/components/DoctorPicker";
import { useBook, useFreeSlots } from "@/features/appointments/hooks";
import { Patient } from "@/features/patients/types";
import { hm, nowHM, todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

export default function BookPage() {
  const [patient, setPatient] = useState<Patient | null>(null);
  const [doctor, setDoctor] = useState("");
  const [date, setDate] = useState(todayISO());
  const [slot, setSlot] = useState<number | null>(null);
  const [reason, setReason] = useState("");
  const [done, setDone] = useState("");
  const slots = useFreeSlots(doctor, date);
  const book = useBook();

  const open = slots.data?.filter((s) => date > todayISO() || hm(s.start_time) > nowHM()) ?? [];
  const selected = open.find((s) => s.id === slot);

  function onBook() {
    if (!patient || !selected) return;
    setDone("");
    book.mutate({ patient: patient.id, slot: selected.id, reason }, {
      onSuccess: (a) => {
        setDone(`Booked ${a.patient_name} with ${a.doctor_name}, ${a.appointment_date} at ${hm(a.start_time)}.`);
        setPatient(null); setSlot(null); setReason("");
      },
    });
  }

  return (
    <div className="max-w-2xl space-y-4">
      <h1 className="text-2xl font-bold">Book appointment</h1>
      {done && <p className="rounded border border-green-600 p-3 text-sm">{done}</p>}
      <PatientPicker value={patient} onChange={setPatient} />
      <DoctorPicker value={doctor} onChange={(id) => { setDoctor(id); setSlot(null); }} />
      <input className="rounded border bg-transparent p-2" type="date" min={todayISO()} value={date}
        onChange={(e) => { setDate(e.target.value); setSlot(null); }} />

      {doctor && (
        <div className="flex flex-wrap gap-2">
          {open.map((s) => (
            <button key={s.id} onClick={() => setSlot(s.id)}
              className={`rounded border px-3 py-1 ${slot === s.id ? "bg-blue-600 text-white" : ""}`}>
              {hm(s.start_time)}
            </button>
          ))}
          {slots.data && open.length === 0 && <p className="text-sm">No free slots. Generate slots or pick another date.</p>}
        </div>
      )}

      <input className="w-full rounded border bg-transparent p-2" placeholder="Reason for visit" maxLength={255}
        value={reason} onChange={(e) => setReason(e.target.value)} />
      {book.isError && <p className="text-sm text-red-500">{errorText(book.error)}</p>}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        disabled={!patient || !selected || book.isPending} onClick={onBook}>
        {book.isPending ? "Booking..." : "Book"}
      </button>
    </div>
  );
}