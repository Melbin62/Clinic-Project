"use client";
import { FormEvent, useState } from "react";
import { errorText } from "@/lib/errors";
import { useSaveNote } from "../hooks";
import { Consultation } from "../types";

const input = "w-full rounded border bg-transparent p-2";

export default function NoteForm({ appointmentId, note }: { appointmentId: number; note: Consultation | null }) {
  const save = useSaveNote();
  const [f, setF] = useState({
    symptoms: note?.symptoms ?? "", diagnosis: note?.diagnosis ?? "",
    advice: note?.advice ?? "", follow_up_date: note?.follow_up_date ?? "",
  });

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    save.mutate({ appointmentId, noteId: note?.id, body: { ...f, follow_up_date: f.follow_up_date || null } });
  }

  return (
    <form onSubmit={onSubmit} className="max-w-2xl space-y-2">
      {(["symptoms", "diagnosis", "advice"] as const).map((key) => (
        <textarea key={key} className={input} rows={2} placeholder={key} required={key !== "advice"}
          value={f[key]} onChange={(e) => setF({ ...f, [key]: e.target.value })} />
      ))}
      <label className="block text-sm">Follow-up date
        <input className={input} type="date" value={f.follow_up_date}
          onChange={(e) => setF({ ...f, follow_up_date: e.target.value })} />
      </label>
      {save.isError && <p className="text-sm text-red-500">{errorText(save.error)}</p>}
      {save.isSuccess && <p className="text-sm text-green-500">Saved.</p>}
      <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={save.isPending}>
        {note ? "Update notes" : "Save notes"}
      </button>
    </form>
  );
}