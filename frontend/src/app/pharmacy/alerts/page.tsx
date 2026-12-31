"use client";
import Table from "@/features/pharmacy/components/Table";
import { useList } from "@/features/pharmacy/hooks";
import { Batch, Stock } from "@/features/pharmacy/types";

export default function AlertsPage() {
  const low = useList<Stock>("/pharmacy/low-stock/");
  const expiring = useList<Batch>("/pharmacy/expiring/?days=30");

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Expiry and low stock</h1>
      <section>
        <h2 className="font-semibold">Low stock</h2>
        <Table head={["Medicine", "In stock", "Reorder level"]}
          rows={(low.data ?? []).map((s) => [`${s.name} ${s.strength}`, s.stock, s.reorder_level])} />
      </section>
      <section>
        <h2 className="font-semibold">Expired or expiring within 30 days</h2>
        <Table head={["Medicine", "Batch", "Expiry", "Quantity"]}
          rows={(expiring.data ?? []).map((b) => [b.medicine_name, b.batch_number, b.expiry_date, b.quantity])} />
      </section>
    </div>
  );
}