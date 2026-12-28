import { AxiosError } from "axios";
import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";
import { Appointment } from "@/features/appointments/types";
import { Consultation, Item, Medicine, PatientDocument, Vitals } from "./types";

const get = <T,>(url: string, params?: object) => apiClient.get<T>(url, { params }).then((r) => r.data);
const list = <T,>(url: string) => get<Paginated<T>>(url, { page_size: 100 }).then((d) => d.results);

export const fetchAppointment = (id: number) => get<Appointment>(`/appointments/${id}/`);
export const fetchVitals = (id: number) => get<Vitals[]>(`/appointments/${id}/vitals/`);
export const addVitals = ({ id, body }: { id: number; body: Record<string, string> }) =>
  apiClient.post(`/appointments/${id}/vitals/`, body).then((r) => r.data);

export const fetchNote = (id: number) =>
  get<Consultation>(`/appointments/${id}/consultation/`).catch((e: AxiosError) => {
    if (e.response?.status === 404) return null; // no notes yet
    throw e;
  });
export const saveNote = ({ appointmentId, noteId, body }:
  { appointmentId: number; noteId?: number; body: object }) =>
  (noteId
    ? apiClient.patch(`/consultations/${noteId}/`, body)
    : apiClient.post(`/appointments/${appointmentId}/consultation/`, body)
  ).then((r) => r.data);

export const fetchHistory = (patientId: number) => list<Consultation>(`/patients/${patientId}/consultations/`);
export const fetchMedicines = () => list<Medicine>("/medicines/");
export const fetchPrescription = (id: number) => get<{ items: Item[]; notes: string }>(`/prescriptions/${id}/`);
export const addPrescription = ({ noteId, items }: { noteId: number; items: Item[] }) =>
  apiClient.post(`/consultations/${noteId}/prescription/`, { items }).then((r) => r.data);

export const fetchDocuments = (patientId: number) => list<PatientDocument>(`/patients/${patientId}/documents/`);
export const uploadDocument = ({ patientId, file, type }: { patientId: number; file: File; type: string }) => {
  const form = new FormData();
  form.append("file", file);
  form.append("document_type", type);
  return apiClient.post(`/patients/${patientId}/documents/`, form).then((r) => r.data);
};

export async function downloadDocument(id: number) {
  const res = await apiClient.get(`/documents/${id}/`, { responseType: "blob" });
  const ext = res.data.type.includes("pdf") ? "pdf" : res.data.type.includes("png") ? "png" : "jpg";
  const link = document.createElement("a");
  link.href = URL.createObjectURL(res.data);
  link.download = `document-${id}.${ext}`;
  link.click();
  URL.revokeObjectURL(link.href);
}