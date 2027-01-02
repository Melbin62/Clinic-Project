"use client";
import { useState } from "react";
import DoctorPicker from "@/features/appointments/components/DoctorPicker";
import SlotChooser from "@/features/portal/SlotChooser";
import { useSend } from "@/features/portal/hooks";
import { todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

export default function BookPage() {
  const [doctor, setDoctor] = useState("");
  const [date, setDate] = useState(todayISO());
  const [slot, setSlot] = useState<number | null>(null);
  const [reason, setReason] = useState("");
  const send = useSend();

  function book() {
    send.mutate({ url: "/me/appointments/", body: { slot, reason } },
      { onSuccess: () => { setSlot(null); setReason(""); } });
  }

  return (
    <div className="max-w-2xl space-y-4">
      <h1 className="text-2xl font-bold">Book appointment</h1>
      <DoctorPicker value={doctor} onChange={(id) => { setDoctor(id); setSlot(null); send.reset(); }} />
      <SlotChooser doctor={doctor} date={date} slot={slot} onDate={setDate} onSlot={setSlot} />
      <input className="w-full rounded border bg-transparent p-2" placeholder="Reason for visit" maxLength={255}
        value={reason} onChange={(e) => setReason(e.target.value)} />
      {send.isError && <p className="text-sm text-red-500">{errorText(send.error)}</p>}
      {send.isSuccess && <p className="text-sm text-green-500">Appointment booked.</p>}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        disabled={!slot || send.isPending} onClick={book}>Book</button>
    </div>
  );
}