import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/admin" },
  { label: "Staff", href: "/admin/staff" },
  { label: "Departments", href: "/admin/departments" },
  { label: "Doctors", href: "/admin/doctors" },
  { label: "Roles", href: "/admin/roles" },
  { label: "Payments and refunds", href: "/admin/billing" },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}