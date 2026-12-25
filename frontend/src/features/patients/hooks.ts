import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createPatient, fetchPatients } from "./api";

export const usePatients = (search: string, page: number) =>
  useQuery({
    queryKey: ["patients", search, page],
    queryFn: () => fetchPatients(search, page),
    placeholderData: keepPreviousData,
  });

export function useCreatePatient() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: createPatient,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["patients"] }),
  });
}