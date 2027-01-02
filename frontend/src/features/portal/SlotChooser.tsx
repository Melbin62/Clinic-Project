"use client";
import { useFreeSlots } from "@/features/appointments/hooks";
import { hm, nowHM, todayISO } from "@/lib/dates";

type Props = {
  doctor: string; date: string; slot: number | null;
  onDate: (d: string) => void; onSlot: (id: number | null) => void;
};

export default function SlotChooser({ doctor, date, slot, onDate, onSlot }: Props) {
  const slots = useFreeSlots(doctor, date);
  const open = slots.data?.filter((s) => date > todayISO() || hm(s.start_time) > nowHM()) ?? [];

  return (
    <div className="space-y-2">
      <input className="rounded border bg-transparent p-2" type="date" min={todayISO()} value={date}
        onChange={(e) => { onDate(e.target.value); onSlot(null); }} />
      <div className="flex flex-wrap gap-2">
        {open.map((s) => (
          <button type="button" key={s.id} onClick={() => onSlot(s.id)}
            className={`rounded border px-3 py-2 ${slot === s.id ? "bg-blue-600 text-white" : ""}`}>
            {hm(s.start_time)}
          </button>
        ))}
      </div>
      {doctor && slots.data && open.length === 0 && <p className="text-sm">No free times. Try another date.</p>}
    </div>
  );
}