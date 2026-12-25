export interface Patient {
  id: number;
  patient_code: string;
  title: string;
  first_name: string;
  last_name: string;
  gender: string;
  date_of_birth: string;
  dob_is_estimated: boolean;
  age: number;
  marital_status: string;
  phone: string;
  email: string;
  city: string;
  state: string;
}

export interface NewPatient {
  title: string;
  first_name: string;
  last_name: string;
  gender: string;
  marital_status: string;
  date_of_birth?: string;
  age_years?: number;
  phone: string;
  email: string;
  address: string;
  pin_code: string;
  state: string;
  city: string;
  locality: string;
  national_id_type: string;
  national_id_number: string;
  consent: boolean;
}