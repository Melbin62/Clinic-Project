"use client";
import AppointmentTable from "@/features/appointments/components/AppointmentTable";
import { useAppointments } from "@/features/appointments/hooks";
import { todayISO } from "@/lib/dates";
import { errorText } from "@/lib/errors";

export default function TodayPage() {
  const appointments = useAppointments(todayISO());

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Today&apos;s appointments</h1>
      {appointments.isLoading && <p>Loading...</p>}
      {appointments.isError && <p className="text-red-500">{errorText(appointments.error)}</p>}
      {appointments.data && <AppointmentTable rows={appointments.data} />}
    </div>
  );
}