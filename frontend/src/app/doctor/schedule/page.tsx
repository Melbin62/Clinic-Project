"use client";
import { useQuery } from "@tanstack/react-query";
import DoctorSchedulePanel from "@/features/doctors/components/DoctorSchedulePanel";
import { apiClient } from "@/lib/apiClient";
import { errorText } from "@/lib/errors";

export default function MySchedulePage() {
  const me = useQuery({
    queryKey: ["doctor", "me"],
    queryFn: () => apiClient.get<{ id: number }>("/doctors/me/").then((r) => r.data),
  });
  if (me.isError) return <p className="text-red-500">{errorText(me.error)}</p>;
  return me.data ? <DoctorSchedulePanel doctorId={me.data.id} /> : <p>Loading...</p>;
}