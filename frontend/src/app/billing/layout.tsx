import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/billing" },
  { label: "Pending bills", href: "/billing/pending" },
  { label: "Create bill", href: "/billing/create" },
  { label: "Payments and refunds", href: "/billing/payments" },
  { label: "Receipts", href: "/billing/receipts" },
  { label: "Daily summary", href: "/billing/summary" },
];

export default function BillingLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}