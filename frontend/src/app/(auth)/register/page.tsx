"use client";
import { FormEvent, useState } from "react";
import Link from "next/link";
import { useSend } from "@/features/portal/hooks";
import { errorText } from "@/lib/errors";

const input = "block w-full rounded border bg-transparent p-2";
const FIELDS = [
  ["first_name", "First name", "text"], ["last_name", "Last name", "text"],
  ["date_of_birth", "Date of birth", "date"], ["phone", "Mobile number", "tel"],
  ["email", "Email", "email"], ["password", "Password", "password"],
  ["address", "Address", "text"], ["pin_code", "Pin code", "text"],
  ["state", "State", "text"], ["city", "City", "text"], ["locality", "Locality", "text"],
];
const CHOICES: [string, string, string[]][] = [
  ["title", "Title", ["Mr", "Mrs", "Ms", "Master", "Dr", "Baby", "Baby of"]],
  ["gender", "Gender", ["male", "female", "other"]],
  ["marital_status", "Marital status", ["single", "married", "divorced", "widowed", "other"]],
];

export default function RegisterPage() {
  const send = useSend();
  const [f, setF] = useState<Record<string, string>>({ title: "Mr", gender: "male", marital_status: "single" });
  const [consent, setConsent] = useState(false);

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send.mutate({ url: "/auth/register/", body: { ...f, consent } });
  }

  if (send.isSuccess) {
    return <p className="p-8">Account created. <Link className="underline" href="/login">Log in</Link></p>;
  }

  return (
    <div className="mx-auto max-w-2xl space-y-4 p-4">
      <h1 className="text-2xl font-bold">Create patient account</h1>
      <form onSubmit={onSubmit} className="grid gap-3 md:grid-cols-2">
        {CHOICES.map(([key, label, options]) => (
          <label key={key} className="text-sm">{label}
            <select className={input} value={f[key]} onChange={(e) => setF({ ...f, [key]: e.target.value })}>
              {options.map((o) => <option key={o} value={o} className="text-black">{o}</option>)}
            </select>
          </label>
        ))}
        {FIELDS.map(([key, label, type]) => (
          <label key={key} className="text-sm">{label}
            <input className={input} type={type} required value={f[key] ?? ""}
              onChange={(e) => setF({ ...f, [key]: e.target.value })} />
          </label>
        ))}
        <label className="flex items-center gap-2 text-sm md:col-span-2">
          <input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} />
          I agree to the terms and to the clinic storing my data.
        </label>
        {send.isError && <p className="text-sm text-red-500 md:col-span-2">{errorText(send.error)}</p>}
        <button className="rounded bg-blue-600 p-2 text-white disabled:opacity-50 md:col-span-2" disabled={send.isPending}>
          Create account
        </button>
      </form>
    </div>
  );
}