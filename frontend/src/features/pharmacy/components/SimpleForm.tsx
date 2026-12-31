"use client";
import { FormEvent, useState } from "react";
import { errorText } from "@/lib/errors";
import { useSend } from "../hooks";

export type Field = {
  name: string;
  label: string;
  type?: "text" | "number" | "date";
  options?: [string | number, string][];
  initial?: string;
  optional?: boolean;
};

const input = "block w-full rounded border bg-transparent p-2";

export default function SimpleForm({ url, fields, label }: { url: string; fields: Field[]; label: string }) {
  const start = () => Object.fromEntries(fields.map((f) => [f.name, f.initial ?? ""]));
  const [values, setValues] = useState<Record<string, string>>(start);
  const send = useSend();

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send.mutate({ url, body: values }, { onSuccess: () => setValues(start()) });
  }

  return (
    <form onSubmit={onSubmit} className="flex flex-wrap items-end gap-2 rounded border p-3">
      {fields.map((f) => (
        <label key={f.name} className="text-xs">{f.label}
          {f.options ? (
            <select className={input} required value={values[f.name]}
              onChange={(e) => setValues({ ...values, [f.name]: e.target.value })}>
              <option value="" className="text-black">Select</option>
              {f.options.map(([v, text]) => <option key={v} value={v} className="text-black">{text}</option>)}
            </select>
          ) : (
            <input className={input} type={f.type ?? "text"} step={f.type === "number" ? "any" : undefined}
              required={!f.optional} value={values[f.name]}
              onChange={(e) => setValues({ ...values, [f.name]: e.target.value })} />
          )}
        </label>
      ))}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={send.isPending}>
        {label}
      </button>
      {send.isError && <p className="w-full text-sm text-red-500">{errorText(send.error)}</p>}
      {send.isSuccess && <p className="w-full text-sm text-green-500">Saved.</p>}
    </form>
  );
}