"use client";
import AppointmentTable from "@/features/appointments/components/AppointmentTable";
import { useQueue } from "@/features/appointments/hooks";

export default function NurseQueuePage() {
  const queue = useQueue();
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Patient queue</h1>
      {queue.data ? <AppointmentTable rows={queue.data} /> : <p>Loading...</p>}
    </div>
  );
}