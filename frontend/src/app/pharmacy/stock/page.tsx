"use client";
import { useState } from "react";
import SimpleForm from "@/features/pharmacy/components/SimpleForm";
import Table from "@/features/pharmacy/components/Table";
import { useList } from "@/features/pharmacy/hooks";
import { Batch, Stock } from "@/features/pharmacy/types";

const FORMS = ["tablet", "capsule", "syrup", "injection", "ointment", "drops", "other"];

export default function StockPage() {
  const [selected, setSelected] = useState<Stock | null>(null);
  const stock = useList<Stock>("/pharmacy/stock/");
  const batches = useList<Batch>(`/medicines/${selected?.id}/batches/`, !!selected);
 
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Stock</h1>
      <SimpleForm url="/medicines/" label="Add medicine" fields={[
        { name: "name", label: "Name" },
        { name: "generic_name", label: "Generic name", optional: true },
        { name: "form", label: "Form", options: FORMS.map((f) => [f, f]) },
        { name: "strength", label: "Strength", optional: true },
        { name: "unit_price", label: "Unit price", type: "number" },
        { name: "reorder_level", label: "Reorder level", type: "number", initial: "0" },
      ]} />

      <Table head={["Medicine", "In stock", "Reorder level", ""]} rows={(stock.data ?? []).map((s) => [
        `${s.name} ${s.strength}`, s.stock, s.reorder_level,
        <button key="b" className="underline" onClick={() => setSelected(s)}>Batches</button>,
      ])} />

      {selected && (
        <section key={selected.id} className="space-y-3">
          <h2 className="text-lg font-semibold">Batches: {selected.name} {selected.strength}</h2>
          <Table head={["Batch", "Expiry", "Quantity"]}
            rows={(batches.data ?? []).map((b) => [b.batch_number, b.expiry_date, b.quantity])} />
          <SimpleForm url={`/medicines/${selected.id}/batches/`} label="Add opening batch" fields={[
            { name: "batch_number", label: "Batch number" },
            { name: "expiry_date", label: "Expiry date", type: "date" },
            { name: "quantity", label: "Quantity", type: "number" },
            { name: "purchase_price", label: "Purchase price", type: "number" },
          ]} />
          <SimpleForm url="/pharmacy/stock/adjust/" label="Adjust stock" fields={[
            { name: "batch", label: "Batch", options: (batches.data ?? []).map((b) => [b.id, b.batch_number]) },
            { name: "movement_type", label: "Type", options: [["adjustment", "Adjustment"], ["wastage", "Wastage"]] },
            { name: "quantity", label: "Change (use minus to remove)", type: "number" },
          ]} />
        </section>
      )}
    </div>
  );
}