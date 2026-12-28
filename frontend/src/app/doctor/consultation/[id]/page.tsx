"use client";
import { useParams } from "next/navigation";
import { useAction } from "@/features/appointments/hooks";
import Documents from "@/features/clinical/components/Documents";
import NoteForm from "@/features/clinical/components/NoteForm";
import PrescriptionForm, { PrescriptionView } from "@/features/clinical/components/PrescriptionSection";
import VitalsTable from "@/features/clinical/components/VitalsTable";
import { useAppointment, useHistory, useNote } from "@/features/clinical/hooks";
import { errorText } from "@/lib/errors";

export default function ConsultationPage() {
  const id = Number(useParams<{ id: string }>().id);
  const appointment = useAppointment(id);
  const note = useNote(id);
  const history = useHistory(appointment.data?.patient);
  const act = useAction();

  if (appointment.isError) return <p className="text-red-500">{errorText(appointment.error)}</p>;
  if (!appointment.data || note.data === undefined) return <p>Loading...</p>;
  const a = appointment.data;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">{a.patient_name} ({a.patient_code})</h1>
      <p className="text-sm">Reason: {a.reason || "-"}. Status: {a.status.replace("_", " ")}</p>

      <section><h2 className="font-semibold">Vitals</h2><VitalsTable appointmentId={id} /></section>

      <section><h2 className="font-semibold">Past visits</h2>
        <ul className="text-sm">
          {history.data?.filter((h) => h.appointment !== id).map((h) => (
            <li key={h.id}>{h.created_at.slice(0, 10)}: {h.diagnosis}</li>
          ))}
        </ul>
      </section>

      <section><h2 className="font-semibold">Notes</h2>
        <NoteForm key={note.data?.id ?? "new"} appointmentId={id} note={note.data} />
      </section>

      {note.data && (
        <section><h2 className="font-semibold">Prescription</h2>
          {note.data.prescription
            ? <PrescriptionView id={note.data.prescription} />
            : <PrescriptionForm noteId={note.data.id} />}
        </section>
      )}

      <section><h2 className="font-semibold">Documents</h2><Documents patientId={a.patient} /></section>

      {a.status === "in_consultation" && (
        <div>
          <button className="rounded bg-green-600 px-4 py-2 text-white"
            onClick={() => act.mutate({ id, action: "complete" })}>Complete appointment</button>
          {act.isError && <p className="text-sm text-red-500">{errorText(act.error)}</p>}
        </div>
      )}
    </div>
  );
}