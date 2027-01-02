"use client";
import { FormEvent, Suspense, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useSend } from "@/features/portal/hooks";
import { errorText } from "@/lib/errors";

function ResetForm() {
  const params = useSearchParams();
  const uid = params.get("uid");
  const token = params.get("token");
  const confirming = !!uid && !!token;
  const [value, setValue] = useState("");
  const send = useSend();

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send.mutate(confirming
      ? { url: "/auth/password/reset/confirm/", body: { uid, token, new_password: value } }
      : { url: "/auth/password/reset/", body: { email: value } });
  }

  return (
    <form onSubmit={onSubmit} className="mx-auto max-w-sm space-y-3 p-6">
      <h1 className="text-xl font-bold">Reset password</h1>
      <input className="w-full rounded border bg-transparent p-2" required
        type={confirming ? "password" : "email"} placeholder={confirming ? "New password" : "Email"}
        value={value} onChange={(e) => setValue(e.target.value)} />
      {send.isError && <p className="text-sm text-red-500">{errorText(send.error)}</p>}
      {send.isSuccess && <p className="text-sm text-green-500">{send.data.detail}</p>}
      <button className="w-full rounded bg-blue-600 p-2 text-white disabled:opacity-50" disabled={send.isPending}>
        {confirming ? "Set new password" : "Send reset link"}
      </button>
      <Link className="block text-sm underline" href="/login">Back to login</Link>
    </form>
  );
}

export default function ResetPasswordPage() {
  return <Suspense><ResetForm /></Suspense>;
}