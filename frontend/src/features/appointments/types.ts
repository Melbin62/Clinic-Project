export interface Appointment {
  id: number;
  patient: number;
  patient_name: string;
  patient_code: string;
  doctor: number;
  doctor_name: string;
  appointment_date: string;
  start_time: string | null;
  source: string;
  token_number: number | null;
  reason: string;
  status: string;
}

export interface Slot {
  id: number;
  slot_date: string;
  start_time: string;
}

export type Action = "confirm" | "check-in" | "no-show" | "cancel" | "start" | "complete";