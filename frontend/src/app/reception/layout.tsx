import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/reception" },
  { label: "Patients", href: "/reception/patients" },
  { label: "Register patient", href: "/reception/patients/new" },
];

export default function ReceptionLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}