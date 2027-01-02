"use client";
import { FormEvent, useState } from "react";
import { useGet, useSend } from "@/features/portal/hooks";
import { errorText } from "@/lib/errors";

const input = "block w-full rounded border bg-transparent p-2";
const EDITABLE = ["email", "address", "pin_code", "state", "city", "locality",
  "emergency_contact_name", "emergency_contact_phone"];
const label = (key: string) => key.replaceAll("_", " ");

function SettingsForm({ url, method, keys, initial, type, button }: {
  url: string; method: "post" | "patch"; keys: string[];
  initial: Record<string, string>; type: string; button: string;
}) {
  const send = useSend();
  const [f, setF] = useState(initial);

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send.mutate({ url, method, body: f });
  }

  return (
    <form onSubmit={onSubmit} className="space-y-2 rounded border p-4">
      {keys.map((k) => (
        <label key={k} className="block text-sm capitalize">{label(k)}
          <input className={input} type={type} value={f[k] ?? ""} onChange={(e) => setF({ ...f, [k]: e.target.value })} />
        </label>
      ))}
      {send.isError && <p className="text-sm text-red-500">{errorText(send.error)}</p>}
      {send.isSuccess && <p className="text-sm text-green-500">Saved.</p>}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={send.isPending}>
        {button}
      </button>
    </form>
  );
}

export default function ProfilePage() {
  const profile = useGet<Record<string, string>>("/me/profile/");
  if (profile.isError) return <p className="text-red-500">{errorText(profile.error)}</p>;
  if (!profile.data) return <p>Loading...</p>;
  const p = profile.data;

  return (
    <div className="max-w-xl space-y-4">
      <h1 className="text-2xl font-bold">Profile</h1>
      <p className="text-sm">{p.first_name} {p.last_name}, {p.patient_code}, {p.phone}</p>
      <SettingsForm url="/me/profile/" method="patch" keys={EDITABLE} type="text" button="Save profile"
        initial={Object.fromEntries(EDITABLE.map((k) => [k, p[k] ?? ""]))} />
      <h2 className="text-lg font-semibold">Change password</h2>
      <SettingsForm url="/auth/password/change/" method="post" keys={["current_password", "new_password"]}
        type="password" button="Change password" initial={{}} />
    </div>
  );
}