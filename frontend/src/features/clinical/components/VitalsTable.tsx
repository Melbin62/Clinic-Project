"use client";
import { useVitals } from "../hooks";

export default function VitalsTable({ appointmentId }: { appointmentId: number }) {
  const vitals = useVitals(appointmentId);
  if (!vitals.data?.length) return <p className="text-sm opacity-70">No vitals recorded.</p>;

  return (
    <table className="w-full text-left text-sm">
      <thead><tr className="border-b">
        {["Time", "BP", "Pulse", "Temp °F", "Weight kg", "Height cm", "SpO2"].map((h) => <th key={h} className="p-2">{h}</th>)}
      </tr></thead>
      <tbody>
        {vitals.data.map((v) => (
          <tr key={v.id} className="border-b">
            <td className="p-2">{new Date(v.created_at).toLocaleTimeString()}</td>
            <td className="p-2">{v.bp_systolic ?? "-"}/{v.bp_diastolic ?? "-"}</td>
            <td className="p-2">{v.pulse ?? "-"}</td>
            <td className="p-2">{v.temperature ?? "-"}</td>
            <td className="p-2">{v.weight_kg ?? "-"}</td>
            <td className="p-2">{v.height_cm ?? "-"}</td>
            <td className="p-2">{v.spo2 ?? "-"}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}