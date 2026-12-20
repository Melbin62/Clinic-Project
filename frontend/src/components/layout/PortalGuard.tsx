"use client";
import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useAppSelector } from "@/store";
import { logout } from "@/lib/auth";
import { ROLE_HOME } from "@/lib/permissions";

export default function PortalGuard({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { status, role, user } = useAppSelector((s) => s.auth);

  // "/reception/today" -> required role "receptionist"
  const segment = "/" + pathname.split("/")[1];
  const requiredRole = Object.keys(ROLE_HOME).find((r) => ROLE_HOME[r] === segment);

  useEffect(() => {
    if (status === "anonymous") router.replace("/login");
    else if (status === "authenticated" && role !== requiredRole) {
      router.replace(role ? ROLE_HOME[role] : "/login");
    }
  }, [status, role, requiredRole, router]);

  if (status !== "authenticated" || role !== requiredRole) {
    return <p className="p-8">Loading...</p>;
  }

  return (
    <div>
      <header className="flex items-center justify-between border-b p-4">
        <span className="font-semibold capitalize">{role} portal</span>
        <span className="flex items-center gap-4">
          {user?.full_name}
          <button
            className="rounded border px-3 py-1"
            onClick={async () => {
              await logout();
              router.replace("/login");
            }}
          >
            Logout
          </button>
        </span>
      </header>
      <main className="p-4">{children}</main>
    </div>
  );
}