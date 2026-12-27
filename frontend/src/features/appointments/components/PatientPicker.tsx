"use client";
import { useState } from "react";
import { usePatients } from "@/features/patients/hooks";
import { Patient } from "@/features/patients/types";

export default function PatientPicker({ value, onChange }: { value: Patient | null; onChange: (p: Patient | null) => void }) {
  const [text, setText] = useState("");
  const patients = usePatients(text.trim(), 1);

  if (value) {
    return (
      <p className="text-sm">
        Patient: <b>{value.first_name} {value.last_name}</b> ({value.patient_code}, {value.phone}){" "}
        <button type="button" className="underline" onClick={() => onChange(null)}>Change</button>
      </p>
    );
  }

  return (
    <div>
      <input className="w-full rounded border bg-transparent p-2" placeholder="Find patient by name, phone or ID"
        value={text} onChange={(e) => setText(e.target.value)} />
      {text.trim().length >= 3 && (
        <ul className="rounded border text-sm">
          {patients.data?.results.map((p) => (
            <li key={p.id}>
              <button type="button" className="w-full p-2 text-left hover:bg-blue-600 hover:text-white"
                onClick={() => { onChange(p); setText(""); }}>
                {p.patient_code} - {p.first_name} {p.last_name} - {p.phone}
              </button>
            </li>
          ))}
          {patients.data?.results.length === 0 && <li className="p-2">No patient found. Register first.</li>}
        </ul>
      )}
    </div>
  );
}