import PortalGuard from "@/components/layout/PortalGuard";

const MENU = [
  { label: "Dashboard", href: "/pharmacy" },
  { label: "Dispense", href: "/pharmacy/dispense" },
  { label: "Stock", href: "/pharmacy/stock" },
  { label: "Expiry and low stock", href: "/pharmacy/alerts" },
  { label: "Suppliers", href: "/pharmacy/suppliers" },
  { label: "Purchases", href: "/pharmacy/purchases" },
];

export default function PharmacyLayout({ children }: { children: React.ReactNode }) {
  return <PortalGuard menu={MENU}>{children}</PortalGuard>;
}