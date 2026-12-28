"use client";
import { useParams } from "next/navigation";
import DoctorSchedulePanel from "@/features/doctors/components/DoctorSchedulePanel";

export default function Page() {
  const { id } = useParams<{ id: string }>();
  return <DoctorSchedulePanel doctorId={Number(id)} />;
}