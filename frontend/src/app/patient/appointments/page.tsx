"use client";
import { useState } from "react";
import { Appointment } from "@/features/appointments/types";
import SlotChooser from "@/features/portal/SlotChooser";
import { useList, useSend } from "@/features/portal/hooks";
import { hm, todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

function Card({ a }: { a: Appointment }) {
  const send = useSend();
  const [moving, setMoving] = useState(false);
  const [date, setDate] = useState(todayISO());
  const [slot, setSlot] = useState<number | null>(null);
  const changeable = ["booked", "confirmed"].includes(a.status) && a.appointment_date >= todayISO();

  function cancel() {
    if (window.confirm("Cancel this appointment?")) send.mutate({ url: `/me/appointments/${a.id}/cancel/` });
  }

  function reschedule() {
    send.mutate({ url: `/me/appointments/${a.id}/reschedule/`, method: "patch", body: { slot } },
      { onSuccess: () => { setMoving(false); setSlot(null); } });
  }

  return (
    <div className="space-y-2 rounded border p-4">
      <p className="font-semibold">{a.appointment_date} {a.start_time ? `at ${hm(a.start_time)}` : ""}</p>
      <p className="text-sm">{a.doctor_name}, <span className="capitalize">{a.status.replace("_", " ")}</span></p>
      {changeable && (
        <div className="flex gap-2 text-sm">
          <button className="rounded border px-3 py-1" onClick={() => setMoving(!moving)}>Reschedule</button>
          <button className="rounded border px-3 py-1" onClick={cancel}>Cancel</button>
        </div>
      )}
      {changeable && moving && (
        <div className="space-y-2">
          <SlotChooser doctor={String(a.doctor)} date={date} slot={slot} onDate={setDate} onSlot={setSlot} />
          <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
            disabled={!slot || send.isPending} onClick={reschedule}>Move appointment</button>
        </div>
      )}
      {send.isError && <p className="text-sm text-red-500">{errorText(send.error)}</p>}
    </div>
  );
}

export default function MyAppointmentsPage() {
  const appointments = useList<Appointment>("/me/appointments/");
  return (
    <div className="max-w-2xl space-y-3">
      <h1 className="text-2xl font-bold">My appointments</h1>
      {appointments.isError && <p className="text-red-500">{errorText(appointments.error)}</p>}
      {appointments.data?.length === 0 && <p>No appointments yet.</p>}
      {appointments.data?.map((a) => <Card key={a.id} a={a} />)}
    </div>
  );
}