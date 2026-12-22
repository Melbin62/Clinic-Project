"use client";
import { useRoles } from "@/features/accounts/hooks";
import { errorText } from "@/lib/errors";

export default function RolesPage() {
  const roles = useRoles();

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Roles</h1>
      {roles.isLoading && <p>Loading...</p>}
      {roles.isError && <p className="text-red-500">{errorText(roles.error)}</p>}
      <div className="grid gap-4 md:grid-cols-2">
        {roles.data?.map((role) => (
          <div key={role.id} className="rounded border p-4">
            <h2 className="font-semibold capitalize">{role.name}</h2>
            <p className="mb-2 text-sm opacity-70">{role.permissions.length} permissions</p>
            <ul className="space-y-1 text-sm">
              {role.permissions.map((p) => (
                <li key={p} className="font-mono">{p}</li>
              ))}
              {role.permissions.length === 0 && <li className="opacity-60">None (own records only)</li>}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
}