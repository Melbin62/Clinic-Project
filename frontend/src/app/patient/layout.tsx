import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Home", href: "/patient" },
  { label: "Find doctors", href: "/patient/doctors" },
  { label: "Book appointment", href: "/patient/book" },
  { label: "My appointments", href: "/patient/appointments" },
  { label: "Prescriptions", href: "/patient/prescriptions" },
  { label: "Records", href: "/patient/records" },
  { label: "Bills", href: "/patient/bills" },
  { label: "Profile", href: "/patient/profile" },
];

export default function PatientLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}