"use client";
import { useState } from "react";
import AppointmentTable from "@/features/appointments/components/AppointmentTable";
import { useAppointments } from "@/features/appointments/hooks";
import { todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

export default function DoctorAppointmentsPage() {
  const [date, setDate] = useState(todayISO());
  const appointments = useAppointments(date);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">My appointments</h1>
      <input className="rounded border bg-transparent p-2" type="date" value={date}
        onChange={(e) => setDate(e.target.value)} />
      {appointments.isError && <p className="text-red-500">{errorText(appointments.error)}</p>}
      {appointments.data && <AppointmentTable rows={appointments.data} />}
    </div>
  );
}