export interface Department {
  id: number;
  name: string;
  description: string;
  is_active: boolean;
}

export interface Doctor {
  id: number;
  full_name: string;
  email: string;
  phone: string;
  department: number;
  department_name: string;
  qualification: string;
  registration_number: string;
  consultation_fee: string;
  slot_minutes: number;
  is_available: boolean;
}

export interface NewDoctor {
  full_name: string;
  email: string;
  phone: string;
  password: string;
  department: number;
  qualification: string;
  registration_number: string;
  consultation_fee: string;
  slot_minutes: number;
}

export interface Schedule {
  id: number;
  weekday: number;
  start_time: string;
  end_time: string;
  break_start: string | null;
  break_end: string | null;
}

export interface Leave {
  id: number;
  start_date: string;
  end_date: string;
  reason: string;
}

export interface LeaveResult {
  leave: Leave;
  blocked_slots: number;
  clashing_slots: { id: number; slot_date: string; start_time: string; end_time: string }[];
}