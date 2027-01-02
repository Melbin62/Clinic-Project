"use client";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { AxiosError } from "axios";
import { login } from "@/lib/auth";
import { ROLE_HOME } from "@/lib/permissions";
import Link from "next/link";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const me = await login(email, password);
      router.replace(me.role ? ROLE_HOME[me.role] : "/");
    } catch (err) {
      const status = (err as AxiosError).response?.status;
      setError(
        status === 429 ? "Too many attempts. Try again in a minute."
          : status === 401 ? "Wrong email or password."
            : "Cannot reach the server."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center">
      <form onSubmit={onSubmit} className="w-full max-w-sm space-y-4 rounded border p-6">
        <h1 className="text-xl font-bold">Login</h1>
        <input className="w-full rounded border p-2" type="email" placeholder="Email"
          value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input className="w-full rounded border p-2" type="password" placeholder="Password"
          value={password} onChange={(e) => setPassword(e.target.value)} required />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button className="w-full rounded bg-blue-600 p-2 text-white disabled:opacity-50" disabled={loading}>
          {loading ? "Signing in..." : "Sign in"}
        </button>
        <div className="flex justify-between text-sm">
          <Link className="underline" href="/register">Create account</Link>
          <Link className="underline" href="/reset-password">Forgot password?</Link>
        </div>
      </form>
    </div>
  );
}