"use client";
import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useAppSelector } from "@/store";
import { logout } from "@/lib/auth";
import { ROLE_HOME } from "@/lib/permissions";
import Link from "next/link";


export type MenuItem = { label: string; href: string };

export default function PortalGuard({ children, menu = [] }: { children: React.ReactNode; menu?: MenuItem[] }) {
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
    <div className="flex min-h-screen flex-col md:flex-row">
      {menu.length > 0 && (
        <nav className="w-full shrink-0 border-b p-4 md:w-56 md:border-b-0 md:border-r">
          <p className="mb-4 font-semibold capitalize">{role} portal</p>
          <ul className="flex flex-wrap gap-1 md:block md:space-y-1">
            {menu.map((item) => (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={`block rounded px-3 py-2 ${pathname === item.href ? "bg-blue-600 text-white" : "hover:bg-white/10"
                    }`}
                >
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      )}
      <div className="flex-1">
        <header className="flex items-center justify-end gap-4 border-b p-4">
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
        </header>
        <main className="p-6">{children}</main>
      </div>
    </div>
  );
}