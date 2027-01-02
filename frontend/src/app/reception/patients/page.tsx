"use client";
import { useState } from "react";
import { usePatients } from "@/features/patients/hooks";
import { errorText } from "@/lib/errors";
import LinkAccount from "@/features/portal/LinkAccount";

export default function PatientsPage() {
  const [text, setText] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const patients = usePatients(search, page);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Patients</h1>
      <form
        className="flex max-w-xl gap-2"
        onSubmit={(e) => { e.preventDefault(); setPage(1); setSearch(text.trim()); }}
      >
        <input className="flex-1 rounded border bg-transparent p-2" placeholder="Search by name, phone or patient ID"
          value={text} onChange={(e) => setText(e.target.value)} />
        <button className="rounded bg-blue-600 px-4 py-2 text-white">Search</button>
      </form>

      {patients.isLoading && <p>Loading...</p>}
      {patients.isError && <p className="text-red-500">{errorText(patients.error)}</p>}
      {patients.data && (
        <>
          <table className="w-full text-left text-sm">
            <thead><tr className="border-b">
              <th className="p-2">ID</th><th className="p-2">Name</th><th className="p-2">Age</th>
              <th className="p-2">Gender</th><th className="p-2">Phone</th><th className="p-2">City</th>
              <th className="p-2"></th>
            </tr></thead>
            <tbody>
              {patients.data.results.map((p) => (
                <tr key={p.id} className="border-b">
                  <td className="p-2">{p.patient_code}</td>
                  <td className="p-2">{p.title} {p.first_name} {p.last_name}</td>
                  <td className="p-2">{p.age}{p.dob_is_estimated ? " (est.)" : ""}</td>
                  <td className="p-2 capitalize">{p.gender}</td>
                  <td className="p-2">{p.phone}</td>
                  <td className="p-2">{p.city}</td>
                  <td className="p-2"><LinkAccount patientId={p.id} /></td>

                </tr>
              ))}
              {patients.data.results.length === 0 && <tr><td className="p-2 opacity-70" colSpan={7}>No patients found.</td></tr>}
            </tbody>
          </table>
          <div className="flex items-center gap-3">
            <button className="rounded border px-3 py-1 disabled:opacity-40" disabled={!patients.data.previous} onClick={() => setPage(page - 1)}>Previous</button>
            <span className="text-sm">Page {page} ({patients.data.count} patients)</span>
            <button className="rounded border px-3 py-1 disabled:opacity-40" disabled={!patients.data.next} onClick={() => setPage(page + 1)}>Next</button>
          </div>
        </>
      )}
    </div>
  );
}