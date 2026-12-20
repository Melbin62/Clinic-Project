"use client";
import { useAppSelector } from "@/store";
import { hasPermission } from "@/lib/permissions";

export default function PermissionGate({ permission, children }: { permission: string; children: React.ReactNode }) {
  const permissions = useAppSelector((s) => s.auth.permissions);
  return hasPermission(permissions, permission) ? <>{children}</> : null;
}