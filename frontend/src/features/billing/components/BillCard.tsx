"use client";
import { useState } from "react";
import PermissionGate from "@/components/PermissionGate";
import { apiClient } from "@/lib/apiClient";
import { errorText } from "@/lib/errors";
import { useSend } from "../hooks";
import { Bill } from "../types";

const input = "rounded border bg-transparent p-2";

async function downloadReceipt(bill: Bill) {
  const res = await apiClient.get(`/bills/${bill.id}/receipt/`, { responseType: "blob" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(res.data);
  link.download = `${bill.bill_number}.pdf`;
  link.click();
  URL.revokeObjectURL(link.href);
}

export default function BillCard({ bill }: { bill: Bill }) {
  const send = useSend();
  const [amount, setAmount] = useState<string | null>(null);
  const [method, setMethod] = useState("cash");
  const [reference, setReference] = useState("");
  const [discount, setDiscount] = useState(bill.discount);

  const open = ["pending", "partially_paid"].includes(bill.status);
  const unpaid = bill.status === "pending" && bill.payments.length === 0;
  const url = `/bills/${bill.id}/`;

  function pay() {
    const value = amount ?? bill.balance;
    if (!window.confirm(`Record ${method} payment of Rs. ${value}?`)) return;
    send.mutate(
      { url: `${url}payments/`, body: { amount: value, method, reference_number: reference } },
      { onSuccess: () => { setAmount(null); setReference(""); } }
    );
  }

  return (
    <div className="space-y-2 rounded border p-4 text-sm">
      <p className="font-semibold">
        {bill.bill_number}, {bill.patient_name} ({bill.patient_code})
      </p>
      <p className="capitalize opacity-70">{bill.bill_type} bill, {bill.status.replace("_", " ")}</p>
      <ul>
        {bill.items.map((i) => <li key={i.id}>{i.description} x {i.quantity}: Rs. {i.amount}</li>)}
      </ul>
      <p>Subtotal {bill.subtotal}, discount {bill.discount}, tax {bill.tax}</p>
      <p>Total Rs. {bill.total}, paid Rs. {bill.paid_amount}, <b>balance Rs. {bill.balance}</b></p>

      {unpaid && (
        <PermissionGate permission="billing.change_bill">
          <div className="flex flex-wrap items-center gap-2">
            Discount
            <input className={`${input} w-28`} type="number" min={0} step="0.01" value={discount}
              onChange={(e) => setDiscount(e.target.value)} />
            <button className="rounded border px-3 py-2"
              onClick={() => send.mutate({ url, method: "patch", body: { discount } })}>Apply discount</button>
          </div>
        </PermissionGate>
      )}

      {open && (
        <PermissionGate permission="billing.record_payment">
          <div className="flex flex-wrap gap-2">
            <input className={`${input} w-28`} type="number" min="0.01" step="0.01" value={amount ?? bill.balance}
              onChange={(e) => setAmount(e.target.value)} />
            <select className={input} value={method} onChange={(e) => setMethod(e.target.value)}>
              <option value="cash" className="text-black">Cash</option>
              <option value="upi" className="text-black">UPI</option>
              <option value="card" className="text-black">Card</option>
            </select>
            <input className={input} placeholder="Reference (optional)" value={reference}
              onChange={(e) => setReference(e.target.value)} />
            <button className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
              disabled={send.isPending} onClick={pay}>Record payment</button>
          </div>
        </PermissionGate>
      )}

      <div className="flex gap-2">
        {bill.payments.length > 0 && (
          <button className="rounded border px-3 py-1" onClick={() => downloadReceipt(bill)}>Download receipt</button>
        )}
        {unpaid && bill.bill_type === "clinic" && (
          <PermissionGate permission="billing.cancel_bill">
            <button className="rounded border px-3 py-1"
              onClick={() => window.confirm(`Cancel ${bill.bill_number}?`) && send.mutate({ url: `${url}cancel/` })}>
              Cancel bill
            </button>
          </PermissionGate>
        )}
      </div>
      {send.isError && <p className="text-red-500">{errorText(send.error)}</p>}
    </div>
  );
}