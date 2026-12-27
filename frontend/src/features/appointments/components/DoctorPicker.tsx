"use client";
import { useState } from "react";
import { useDepartments } from "@/features/doctors/hooks";
import { useBookableDoctors } from "../hooks";

const input = "rounded border bg-transparent p-2";

export default function DoctorPicker({ value, onChange }: { value: string; onChange: (id: string) => void }) {
  const [department, setDepartment] = useState("");
  const departments = useDepartments();
  const doctors = useBookableDoctors(department);

  return (
    <div className="flex flex-wrap gap-2">
      <select className={input} value={department}
        onChange={(e) => { setDepartment(e.target.value); onChange(""); }}>
        <option value="" className="text-black">Select department</option>
        {departments.data?.filter((d) => d.is_active).map((d) => (
          <option key={d.id} value={d.id} className="text-black">{d.name}</option>
        ))}
      </select>
      <select className={input} value={value} disabled={!department} onChange={(e) => onChange(e.target.value)}>
        <option value="" className="text-black">Select doctor</option>
        {doctors.data?.map((d) => (
          <option key={d.id} value={d.id} className="text-black">{d.full_name}</option>
        ))}
      </select>
    </div>
  );
}