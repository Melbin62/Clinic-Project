import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";
import { NewPatient, Patient } from "./types";

export const fetchPatients = (search: string, page: number) =>
  apiClient.get<Paginated<Patient>>("/patients/", { params: { search, page } }).then((r) => r.data);

export const createPatient = (body: NewPatient) =>
  apiClient.post<Patient>("/patients/", body).then((r) => r.data);