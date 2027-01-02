"use client";
import Link from "next/link";
import { useList } from "@/features/portal/hooks";
import { Doctor } from "@/features/doctors/types";
import { errorText } from "@/lib/errors";

export default function DoctorsPage() {
  const doctors = useList<Doctor>("/doctors/");
  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold">Our doctors</h1>
      {doctors.isError && <p className="text-red-500">{errorText(doctors.error)}</p>}
      {doctors.data?.map((d) => (
        <div key={d.id} className="rounded border p-4">
          <p className="font-semibold">{d.full_name}</p>
          <p className="text-sm">{d.department_name}. {d.qualification}</p>
          <p className="text-sm">Consultation fee: Rs. {d.consultation_fee}</p>
        </div>
      ))}
      <Link className="underline" href="/patient/book">Book appointment</Link>
    </div>
  );
}