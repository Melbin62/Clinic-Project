import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/reception" },
  { label: "Patients", href: "/reception/patients" },
  { label: "Register patient", href: "/reception/patients/new" },
  { label: "Book appointment", href: "/reception/book" },
  { label: "Today", href: "/reception/today" },
  { label: "Walk-in", href: "/reception/walk-in" },
];

export default function ReceptionLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}