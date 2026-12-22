export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface StaffUser {
  id: number;
  email: string;
  phone: string;
  full_name: string;
  is_active: boolean;
  role_name: string | null;
  created_at: string;
}

export interface Role {
  id: number;
  name: string;
  permissions: string[];
}

export interface NewStaff {
  email: string;
  phone: string;
  full_name: string;
  password: string;
  role: string;
}