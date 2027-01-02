export interface Payment {
  id: number; bill: number; bill_number: string; amount: string;
  method: string; reference_number: string; paid_at: string; refunded: string;
}
export interface Bill {
  id: number; bill_number: string; bill_type: string; patient_name: string; patient_code: string;
  subtotal: string; discount: string; tax: string; total: string; paid_amount: string;
  balance: string; status: string; created_at: string;
  items: { id: number; description: string; quantity: number; amount: string }[];
  payments: Payment[];
}
export interface Summary {
  methods: Record<string, { collected: string; refunded: string; net: string }>;
  net_total: string;
}