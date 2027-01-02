"use client";
import PermissionGate from "@/components/PermissionGate";
import { errorText } from "@/lib/errors";
import { useSend } from "./hooks";

export default function LinkAccount({ patientId }: { patientId: number }) {
  const send = useSend();

  function link() {
    const email = window.prompt("Check the patient's ID first. Then enter their account email:");
    if (email) send.mutate({ url: `/patients/${patientId}/link-account/`, body: { email: email.trim() } });
  }

  return (
    <PermissionGate permission="patients.change_patient">
      <button className="underline" onClick={link}>Link account</button>
      {send.isSuccess && <span className="ml-2 text-green-500">Linked.</span>}
      {send.isError && <span className="ml-2 text-red-500">{errorText(send.error)}</span>}
    </PermissionGate>
  );
}