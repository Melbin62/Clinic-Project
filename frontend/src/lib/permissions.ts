export const ROLE_HOME: Record<string, string> = {
  admin: "/admin",
  doctor: "/doctor",
  receptionist: "/reception",
  nurse: "/nurse",
  pharmacy: "/pharmacy",
  billing: "/billing",
  patient: "/patient",
};

export const hasPermission = (permissions: string[], needed: string) =>
  permissions.includes(needed);