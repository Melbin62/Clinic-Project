import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as api from "./api";

export const useAppointment = (id: number) =>
  useQuery({ queryKey: ["appointments", "detail", id], queryFn: () => api.fetchAppointment(id) });
export const useVitals = (id: number) =>
  useQuery({ queryKey: ["vitals", id], queryFn: () => api.fetchVitals(id) });
export const useNote = (id: number) =>
  useQuery({ queryKey: ["note", id], queryFn: () => api.fetchNote(id) });
export const useHistory = (patientId?: number) =>
  useQuery({ queryKey: ["history", patientId], queryFn: () => api.fetchHistory(patientId!), enabled: !!patientId });
export const useMedicines = () => useQuery({ queryKey: ["medicines"], queryFn: api.fetchMedicines });
export const usePrescription = (id: number) =>
  useQuery({ queryKey: ["prescription", id], queryFn: () => api.fetchPrescription(id) });
export const useDocuments = (patientId?: number) =>
  useQuery({ queryKey: ["documents", patientId], queryFn: () => api.fetchDocuments(patientId!), enabled: !!patientId });

function useSaving<V, D>(fn: (v: V) => Promise<D>, key: string) {
  const qc = useQueryClient();
  return useMutation({ mutationFn: fn, onSuccess: () => qc.invalidateQueries({ queryKey: [key] }) });
}

export const useAddVitals = () => useSaving(api.addVitals, "vitals");
export const useSaveNote = () => useSaving(api.saveNote, "note");
export const useAddPrescription = () => useSaving(api.addPrescription, "note");
export const useUpload = () => useSaving(api.uploadDocument, "documents");