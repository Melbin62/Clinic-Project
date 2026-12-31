export interface Medicine { id: number; name: string; strength: string; form: string; is_active: boolean }
export interface Stock { id: number; name: string; strength: string; reorder_level: number; stock: number }
export interface Batch {
  id: number; medicine_name: string; batch_number: string; expiry_date: string; quantity: number;
}
export interface Supplier { id: number; name: string; contact_person: string; phone: string; email: string }
export interface Purchase {
  id: number; supplier: number; invoice_number: string; purchase_date: string;
  total_amount: string; status: "ordered" | "received";
}
export interface QueueRow {
  id: number;
  patient_name: string;
  doctor_name: string;
  items: {
    id: number; medicine: number; medicine_name: string;
    quantity: number; quantity_dispensed: number; dosage: string; frequency: string;
  }[];
}