export interface Vitals {
  id: number;
  bp_systolic: number | null;
  bp_diastolic: number | null;
  pulse: number | null;
  temperature: string | null;
  weight_kg: string | null;
  height_cm: string | null;
  spo2: number | null;
  created_at: string;
}

export interface Consultation {
  id: number;
  appointment: number;
  symptoms: string;
  diagnosis: string;
  advice: string;
  follow_up_date: string | null;
  created_at: string;
  prescription: number | null;
}

export interface Medicine {
  id: number;
  name: string;
  strength: string;
  is_active: boolean;
}

export interface Item {
  medicine: number;
  medicine_name?: string;
  dosage: string;
  frequency: string;
  duration_days: number;
  quantity: number;
  instructions: string;
}

export interface PatientDocument {
  id: number;
  document_type: string;
  created_at: string;
}