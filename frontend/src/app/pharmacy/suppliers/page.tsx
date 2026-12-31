"use client";
import SimpleForm from "@/features/pharmacy/components/SimpleForm";
import Table from "@/features/pharmacy/components/Table";
import { useList } from "@/features/pharmacy/hooks";
import { Supplier } from "@/features/pharmacy/types";

export default function SuppliersPage() {
  const suppliers = useList<Supplier>("/suppliers/");
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Suppliers</h1>
      <SimpleForm url="/suppliers/" label="Add supplier" fields={[
        { name: "name", label: "Name" },
        { name: "contact_person", label: "Contact person", optional: true },
        { name: "phone", label: "Phone" },
        { name: "email", label: "Email", optional: true },
        { name: "address", label: "Address", optional: true },
      ]} />
      <Table head={["Name", "Contact", "Phone", "Email"]}
        rows={(suppliers.data ?? []).map((s) => [s.name, s.contact_person, s.phone, s.email])} />
    </div>
  );
}