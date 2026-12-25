"use client";
import Link from "next/link";
import { FormEvent, useState } from "react";
import PermissionGate from "@/components/PermissionGate";
import { useCreateDoctor, useDepartments, useDoctors } from "@/features/doctors/hooks";
import { errorText } from "@/lib/errors";

const input = "w-full rounded border bg-transparent p-2";
const empty = {
  full_name: "", email: "", phone: "", password: "", department: "", qualification: "",
  registration_number: "", consultation_fee: "", slot_minutes: "15",
};

export default function DoctorsPage() {
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(empty);
  const doctors = useDoctors(page);
  const departments = useDepartments();
  const create = useCreateDoctor();

  const set = (key: keyof typeof empty) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm({ ...form, [key]: e.target.value });

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    create.mutate(
      { ...form, department: Number(form.department), slot_minutes: Number(form.slot_minutes) },
      { onSuccess: () => { setForm(empty); setShowForm(false); } }
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Doctors</h1>
        <PermissionGate permission="doctors.add_doctor">
          <button className="rounded bg-blue-600 px-4 py-2 text-white" onClick={() => setShowForm(!showForm)}>
            {showForm ? "Close" : "Add doctor"}
          </button>
        </PermissionGate>
      </div>

      {showForm && (
        <form onSubmit={onSubmit} className="grid max-w-xl gap-3 rounded border p-4">
          <input className={input} placeholder="Full name" value={form.full_name} onChange={set("full_name")} required />
          <input className={input} type="email" placeholder="Email (login)" value={form.email} onChange={set("email")} required />
          <input className={input} placeholder="Phone" value={form.phone} onChange={set("phone")} required />
          <input className={input} type="password" placeholder="Password (min 8)" minLength={8} value={form.password} onChange={set("password")} required />
          <select className={input} value={form.department} onChange={set("department")} required>
            <option value="" className="text-black">Select department</option>
            {departments.data?.filter((d) => d.is_active).map((d) => (
              <option key={d.id} value={d.id} className="text-black">{d.name}</option>
            ))}
          </select>
          <input className={input} placeholder="Qualification" value={form.qualification} onChange={set("qualification")} />
          <input className={input} placeholder="Registration number" value={form.registration_number} onChange={set("registration_number")} required />
          <input className={input} type="number" min="0" step="0.01" placeholder="Consultation fee" value={form.consultation_fee} onChange={set("consultation_fee")} required />
          <input className={input} type="number" min="5" max="120" placeholder="Slot minutes" value={form.slot_minutes} onChange={set("slot_minutes")} required />
          {create.isError && <p className="text-sm text-red-500">{errorText(create.error)}</p>}
          <button className="rounded bg-blue-600 p-2 text-white disabled:opacity-50" disabled={create.isPending}>
            {create.isPending ? "Saving..." : "Create doctor"}
          </button>
        </form>
      )}

      {doctors.isLoading && <p>Loading...</p>}
      {doctors.isError && <p className="text-red-500">{errorText(doctors.error)}</p>}
      {doctors.data && (
        <>
          <table className="w-full text-left text-sm">
            <thead><tr className="border-b">
              <th className="p-2">Name</th><th className="p-2">Department</th><th className="p-2">Fee</th>
              <th className="p-2">Slot</th><th className="p-2">Available</th><th className="p-2"></th>
            </tr></thead>
            <tbody>
              {doctors.data.results.map((d) => (
                <tr key={d.id} className="border-b">
                  <td className="p-2">{d.full_name}</td>
                  <td className="p-2">{d.department_name}</td>
                  <td className="p-2">{d.consultation_fee}</td>
                  <td className="p-2">{d.slot_minutes} min</td>
                  <td className="p-2">{d.is_available ? "Yes" : "No"}</td>
                  <td className="p-2"><Link className="underline" href={`/admin/doctors/${d.id}`}>Schedule and leave</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="flex items-center gap-3">
            <button className="rounded border px-3 py-1 disabled:opacity-40" disabled={!doctors.data.previous} onClick={() => setPage(page - 1)}>Previous</button>
            <span className="text-sm">Page {page} ({doctors.data.count} doctors)</span>
            <button className="rounded border px-3 py-1 disabled:opacity-40" disabled={!doctors.data.next} onClick={() => setPage(page + 1)}>Next</button>
          </div>
        </>
      )}
    </div>
  );
}