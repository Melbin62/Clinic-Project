"use client";
import PermissionGate from "@/components/PermissionGate";
import { errorText } from "@/lib/errors";
import { hm, todayISO } from "@/lib/dates";
import { useAction } from "../hooks";
import { Action, Appointment } from "../types";
import Link from "next/link";

const BUTTONS: { action: Action; label: string; from: string[]; permission: string }[] = [
  { action: "confirm", label: "Confirm", from: ["booked"], permission: "appointments.confirm_appointment" },
  { action: "check-in", label: "Check in", from: ["booked", "confirmed"], permission: "appointments.checkin_appointment" },
  { action: "no-show", label: "No show", from: ["booked", "confirmed"], permission: "appointments.mark_no_show" },
  { action: "cancel", label: "Cancel", from: ["booked", "confirmed"], permission: "appointments.change_appointment" },
  { action: "start", label: "Start", from: ["checked_in"], permission: "appointments.start_consultation" },
  { action: "complete", label: "Complete", from: ["in_consultation"], permission: "appointments.complete_appointment" },
];

export default function AppointmentTable({ rows }: { rows: Appointment[] }) {
  const act = useAction();
  const today = todayISO();

  function run(a: Appointment, action: Action, label: string) {
    if ((action === "cancel" || action === "no-show") && !window.confirm(`${label}: ${a.patient_name}?`)) return;
    act.mutate({ id: a.id, action });
  }

  return (
    <div className="space-y-2">
      {act.isError && <p className="text-sm text-red-500">{errorText(act.error)}</p>}
      <table className="w-full text-left text-sm">
        <thead><tr className="border-b">
          <th className="p-2">Time / Token</th><th className="p-2">Patient</th><th className="p-2">Doctor</th>
          <th className="p-2">Reason</th><th className="p-2">Status</th><th className="p-2">Actions</th>
        </tr></thead>
        <tbody>
          {rows.map((a) => (
            <tr key={a.id} className="border-b">
              <td className="p-2">{a.token_number ? `Token ${a.token_number}` : hm(a.start_time)}</td>
              <td className="p-2">{a.patient_name} ({a.patient_code})</td>
              <td className="p-2">{a.doctor_name}</td>
              <td className="p-2">{a.reason}</td>
              <td className="p-2 capitalize">{a.status.replace("_", " ")}</td>
              <td className="p-2">
                <div className="flex flex-wrap gap-1">
                  {BUTTONS.filter((b) => b.from.includes(a.status))
                    .filter((b) => b.action !== "check-in" || a.appointment_date === today)
                    .filter((b) => b.action !== "no-show" || a.appointment_date <= today)
                    .map((b) => (
                      <PermissionGate key={b.action} permission={b.permission}>
                        <button className="rounded border px-2 py-1 disabled:opacity-40" disabled={act.isPending}
                          onClick={() => run(a, b.action, b.label)}>{b.label}</button>
                      </PermissionGate>
                    ))}
                  {["checked_in", "in_consultation"].includes(a.status) && (
                    <PermissionGate permission="clinical.add_vitals">
                      <Link className="underline" href={`/nurse/vitals/${a.id}`}>Vitals</Link>
                    </PermissionGate>
                  )}
                  {["in_consultation", "completed"].includes(a.status) && (
                    <PermissionGate permission="clinical.write_consultation">
                      <Link className="underline" href={`/doctor/consultation/${a.id}`}>Open</Link>
                    </PermissionGate>
                  )}

                </div>
              </td>
            </tr>
          ))}
          {rows.length === 0 && <tr><td className="p-2 opacity-70" colSpan={6}>No appointments.</td></tr>}
        </tbody>
      </table>
    </div>
  );
}