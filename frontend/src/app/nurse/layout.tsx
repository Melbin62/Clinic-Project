import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/nurse" },
  { label: "Patient queue", href: "/nurse/queue" },
];

export default function NurseLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}