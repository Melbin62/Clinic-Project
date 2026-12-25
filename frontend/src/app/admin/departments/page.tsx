"use client";
import { FormEvent, useState } from "react";
import PermissionGate from "@/components/PermissionGate";
import { useCreateDepartment, useDepartments, useSetDepartmentActive } from "@/features/doctors/hooks";
import { errorText } from "@/lib/errors";

const input = "w-full rounded border bg-transparent p-2";

export default function DepartmentsPage() {
  const departments = useDepartments();
  const create = useCreateDepartment();
  const toggle = useSetDepartmentActive();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    create.mutate({ name, description }, { onSuccess: () => { setName(""); setDescription(""); } });
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Departments</h1>

      <PermissionGate permission="doctors.add_department">
        <form onSubmit={onSubmit} className="grid max-w-xl gap-3 rounded border p-4">
          <input className={input} placeholder="Department name" value={name} onChange={(e) => setName(e.target.value)} required />
          <input className={input} placeholder="Description (optional)" value={description} onChange={(e) => setDescription(e.target.value)} />
          {create.isError && <p className="text-sm text-red-500">{errorText(create.error)}</p>}
          <button className="rounded bg-blue-600 p-2 text-white disabled:opacity-50" disabled={create.isPending}>Add department</button>
        </form>
      </PermissionGate>

      {departments.isLoading && <p>Loading...</p>}
      {departments.isError && <p className="text-red-500">{errorText(departments.error)}</p>}
      <table className="w-full text-left text-sm">
        <thead><tr className="border-b"><th className="p-2">Name</th><th className="p-2">Description</th><th className="p-2">Status</th><th className="p-2"></th></tr></thead>
        <tbody>
          {departments.data?.map((d) => (
            <tr key={d.id} className="border-b">
              <td className="p-2">{d.name}</td>
              <td className="p-2">{d.description}</td>
              <td className="p-2">{d.is_active ? "Active" : "Inactive"}</td>
              <td className="p-2">
                <PermissionGate permission="doctors.change_department">
                  <button className="rounded border px-3 py-1" onClick={() => toggle.mutate({ id: d.id, active: !d.is_active })}>
                    {d.is_active ? "Deactivate" : "Activate"}
                  </button>
                </PermissionGate>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}