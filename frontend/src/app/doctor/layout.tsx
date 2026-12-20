import PortalGuard from "@/components/layout/PortalGuard";

export default function PortalLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard>{children}</PortalGuard>;
}