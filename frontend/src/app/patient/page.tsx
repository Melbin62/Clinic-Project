"use client";
import Link from "next/link";
import { useGet } from "@/features/portal/hooks";
import { errorText } from "@/lib/errors";

export default function PatientHome() {
  const profile = useGet<{ first_name: string; patient_code: string }>("/me/profile/");
  if (profile.isError) return <p className="text-red-500">{errorText(profile.error)}</p>;
  if (!profile.data) return <p>Loading...</p>;

  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold">Hello, {profile.data.first_name}</h1>
      <p>Your patient ID is {profile.data.patient_code}.</p>
      <Link className="inline-block rounded bg-blue-600 px-4 py-2 text-white" href="/patient/book">
        Book appointment
      </Link>
    </div>
  );
}