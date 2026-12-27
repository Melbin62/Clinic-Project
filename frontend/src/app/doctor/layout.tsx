import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/doctor" },
  { label: "Appointments", href: "/doctor/appointments" },
];

export default function DoctorLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}