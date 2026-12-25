"use client";
import { FormEvent, useState } from "react";
import { useParams } from "next/navigation";
import {
  useAddLeave, useAddSchedule, useDeleteLeave, useDeleteSchedule, useDoctor,
  useGenerateSlots, useLeaves, useSchedules,
} from "@/features/doctors/hooks";
import { errorText } from "@/lib/errors";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const input = "rounded border bg-transparent p-2";
const hm = (t: string | null) => (t ? t.slice(0, 5) : "-");

export default function DoctorDetailPage() {
  const { id } = useParams<{ id: string }>();
  const doctorId = Number(id);

  const doctor = useDoctor(doctorId);
  const schedules = useSchedules(doctorId);
  const leaves = useLeaves(doctorId);
  const addSchedule = useAddSchedule();
  const deleteSchedule = useDeleteSchedule();
  const addLeave = useAddLeave();
  const deleteLeave = useDeleteLeave();
  const generate = useGenerateSlots();

  const [sch, setSch] = useState({ weekday: "0", start_time: "09:00", end_time: "13:00", break_start: "", break_end: "" });
  const [leave, setLeave] = useState({ start_date: "", end_date: "", reason: "" });
  const [range, setRange] = useState({ date_from: "", date_to: "" });
  const [notice, setNotice] = useState("");

  function onAddSchedule(e: FormEvent) {
    e.preventDefault();
    addSchedule.mutate({
      doctorId, weekday: Number(sch.weekday), start_time: sch.start_time, end_time: sch.end_time,
      break_start: sch.break_start || null, break_end: sch.break_end || null,
    });
  }

  function onAddLeave(e: FormEvent) {
    e.preventDefault();
    setNotice("");
    addLeave.mutate({ doctorId, ...leave }, {
      onSuccess: (r) => {
        setNotice(`Leave saved. ${r.blocked_slots} free slots blocked. ${r.clashing_slots.length} booked slots need to be rescheduled or cancelled.`);
        setLeave({ start_date: "", end_date: "", reason: "" });
      },
    });
  }

  function onGenerate(e: FormEvent) {
    e.preventDefault();
    setNotice("");
    generate.mutate({ doctor: doctorId, ...range }, {
      onSuccess: (r) => setNotice(`${r.created} new slots created.`),
    });
  }

  if (doctor.isLoading) return <p>Loading...</p>;
  if (doctor.isError) return <p className="text-red-500">{errorText(doctor.error)}</p>;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">{doctor.data?.full_name}</h1>
        <p className="text-sm opacity-70">{doctor.data?.department_name}, {doctor.data?.slot_minutes} minute slots</p>
      </div>

      {notice && <p className="rounded border border-green-600 p-3 text-sm">{notice}</p>}

      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Weekly schedule</h2>
        <table className="w-full max-w-2xl text-left text-sm">
          <thead><tr className="border-b"><th className="p-2">Day</th><th className="p-2">Hours</th><th className="p-2">Break</th><th className="p-2"></th></tr></thead>
          <tbody>
            {schedules.data?.map((s) => (
              <tr key={s.id} className="border-b">
                <td className="p-2">{DAYS[s.weekday]}</td>
                <td className="p-2">{hm(s.start_time)} to {hm(s.end_time)}</td>
                <td className="p-2">{s.break_start ? `${hm(s.break_start)} to ${hm(s.break_end)}` : "-"}</td>
                <td className="p-2"><button className="rounded border px-3 py-1" onClick={() => deleteSchedule.mutate(s.id)}>Remove</button></td>
              </tr>
            ))}
          </tbody>
        </table>
        <form onSubmit={onAddSchedule} className="flex flex-wrap items-end gap-2">
          <select className={input} value={sch.weekday} onChange={(e) => setSch({ ...sch, weekday: e.target.value })}>
            {DAYS.map((d, i) => <option key={d} value={i} className="text-black">{d}</option>)}
          </select>
          <label className="text-xs">Start<input className={`${input} block`} type="time" value={sch.start_time} onChange={(e) => setSch({ ...sch, start_time: e.target.value })} required /></label>
          <label className="text-xs">End<input className={`${input} block`} type="time" value={sch.end_time} onChange={(e) => setSch({ ...sch, end_time: e.target.value })} required /></label>
          <label className="text-xs">Break start<input className={`${input} block`} type="time" value={sch.break_start} onChange={(e) => setSch({ ...sch, break_start: e.target.value })} /></label>
          <label className="text-xs">Break end<input className={`${input} block`} type="time" value={sch.break_end} onChange={(e) => setSch({ ...sch, break_end: e.target.value })} /></label>
          <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={addSchedule.isPending}>Add</button>
        </form>
        {addSchedule.isError && <p className="text-sm text-red-500">{errorText(addSchedule.error)}</p>}
      </section>

      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Generate slots</h2>
        <form onSubmit={onGenerate} className="flex flex-wrap items-end gap-2">
          <label className="text-xs">From<input className={`${input} block`} type="date" value={range.date_from} onChange={(e) => setRange({ ...range, date_from: e.target.value })} required /></label>
          <label className="text-xs">To<input className={`${input} block`} type="date" value={range.date_to} onChange={(e) => setRange({ ...range, date_to: e.target.value })} required /></label>
          <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={generate.isPending}>Generate</button>
        </form>
        {generate.isError && <p className="text-sm text-red-500">{errorText(generate.error)}</p>}
        <p className="text-xs opacity-70">Up to 62 days at a time. Running it again does not create duplicates.</p>
      </section>

      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Leave</h2>
        <table className="w-full max-w-2xl text-left text-sm">
          <thead><tr className="border-b"><th className="p-2">From</th><th className="p-2">To</th><th className="p-2">Reason</th><th className="p-2"></th></tr></thead>
          <tbody>
            {leaves.data?.map((l) => (
              <tr key={l.id} className="border-b">
                <td className="p-2">{l.start_date}</td>
                <td className="p-2">{l.end_date}</td>
                <td className="p-2">{l.reason}</td>
                <td className="p-2"><button className="rounded border px-3 py-1" onClick={() => deleteLeave.mutate(l.id)}>Cancel leave</button></td>
              </tr>
            ))}
          </tbody>
        </table>
        <form onSubmit={onAddLeave} className="flex flex-wrap items-end gap-2">
          <label className="text-xs">From<input className={`${input} block`} type="date" value={leave.start_date} onChange={(e) => setLeave({ ...leave, start_date: e.target.value })} required /></label>
          <label className="text-xs">To<input className={`${input} block`} type="date" value={leave.end_date} onChange={(e) => setLeave({ ...leave, end_date: e.target.value })} required /></label>
          <input className={input} placeholder="Reason" value={leave.reason} onChange={(e) => setLeave({ ...leave, reason: e.target.value })} />
          <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50" disabled={addLeave.isPending}>Add leave</button>
        </form>
        {addLeave.isError && <p className="text-sm text-red-500">{errorText(addLeave.error)}</p>}
      </section>
    </div>
  );
}