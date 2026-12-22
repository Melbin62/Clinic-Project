"use client";
import { FormEvent, useState } from "react";
import PermissionGate from "@/components/PermissionGate";
import { useCreateUser, useSetUserActive, useUsers } from "@/features/accounts/hooks";
import { errorText } from "@/lib/errors";

const STAFF_ROLES = ["admin", "doctor", "receptionist", "nurse", "pharmacy", "billing"];
const empty = { email: "", phone: "", full_name: "", password: "", role: "receptionist" };

export default function StaffPage() {
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(empty);
  const [message, setMessage] = useState("");

  const users = useUsers(page);
  const create = useCreateUser();
  const toggle = useSetUserActive();

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMessage("");
    create.mutate(form, {
      onSuccess: () => {
        setForm(empty);
        setShowForm(false);
      },
    });
  }

  const set = (key: keyof typeof empty) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm({ ...form, [key]: e.target.value });

  const input = "w-full rounded border bg-transparent p-2";

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Staff</h1>
        <PermissionGate permission="accounts.add_user">
          <button className="rounded bg-blue-600 px-4 py-2 text-white" onClick={() => setShowForm(!showForm)}>
            {showForm ? "Close" : "Add staff"}
          </button>
        </PermissionGate>
      </div>

      {showForm && (
        <form onSubmit={onSubmit} className="grid max-w-xl gap-3 rounded border p-4">
          <input className={input} placeholder="Full name" value={form.full_name} onChange={set("full_name")} required />
          <input className={input} type="email" placeholder="Email" value={form.email} onChange={set("email")} required />
          <input className={input} placeholder="Phone" value={form.phone} onChange={set("phone")} required />
          <input className={input} type="password" placeholder="Password (min 8 characters)" minLength={8}
            value={form.password} onChange={set("password")} required />
          <select className={input} value={form.role} onChange={set("role")}>
            {STAFF_ROLES.map((r) => (
              <option key={r} value={r} className="text-black">{r}</option>
            ))}
          </select>
          {create.isError && <p className="text-sm text-red-500">{errorText(create.error)}</p>}
          <button className="rounded bg-blue-600 p-2 text-white disabled:opacity-50" disabled={create.isPending}>
            {create.isPending ? "Saving..." : "Create staff"}
          </button>
        </form>
      )}

      {message && <p className="text-sm text-red-500">{message}</p>}
      {users.isLoading && <p>Loading...</p>}
      {users.isError && <p className="text-red-500">{errorText(users.error)}</p>}

      {users.data && (
        <>
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b">
                <th className="p-2">Name</th>
                <th className="p-2">Email</th>
                <th className="p-2">Phone</th>
                <th className="p-2">Role</th>
                <th className="p-2">Status</th>
                <th className="p-2"></th>
              </tr>
            </thead>
            <tbody>
              {users.data.results.map((u) => (
                <tr key={u.id} className="border-b">
                  <td className="p-2">{u.full_name}</td>
                  <td className="p-2">{u.email}</td>
                  <td className="p-2">{u.phone}</td>
                  <td className="p-2 capitalize">{u.role_name ?? "none"}</td>
                  <td className="p-2">{u.is_active ? "Active" : "Inactive"}</td>
                  <td className="p-2">
                    <PermissionGate permission="accounts.change_user">
                      <button
                        className="rounded border px-3 py-1"
                        onClick={() =>
                          toggle.mutate(
                            { id: u.id, active: !u.is_active },
                            { onError: (err) => setMessage(errorText(err)) }
                          )
                        }
                      >
                        {u.is_active ? "Deactivate" : "Activate"}
                      </button>
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className="flex items-center gap-3">
            <button className="rounded border px-3 py-1 disabled:opacity-40" disabled={!users.data.previous}
              onClick={() => setPage(page - 1)}>Previous</button>
            <span className="text-sm">Page {page} ({users.data.count} users)</span>
            <button className="rounded border px-3 py-1 disabled:opacity-40" disabled={!users.data.next}
              onClick={() => setPage(page + 1)}>Next</button>
          </div>
        </>
      )}
    </div>
  );
}