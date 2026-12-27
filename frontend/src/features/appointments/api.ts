import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";
import { Doctor } from "@/features/doctors/types";
import { Action, Appointment, Slot } from "./types";

const list = <T,>(url: string, params: object = {}) =>
  apiClient
    .get<Paginated<T>>(url, { params: { page_size: 100, ...params } })
    .then((r) => r.data.results);

export const fetchBookableDoctors = (department: string) =>
  list<Doctor>("/doctors/", { department });
export const fetchFreeSlots = (doctor: string, date: string) =>
  list<Slot>("/slots/", { doctor, date, status: "available" });
export const fetchAppointments = (date: string) =>
  list<Appointment>("/appointments/", { date });
export const fetchQueue = () => list<Appointment>("/appointments/queue/");

export const bookAppointment = (body: { patient: number; slot: number; reason: string }) =>
  apiClient.post<Appointment>("/appointments/", body).then((r) => r.data);
export const createWalkIn = (body: { patient: number; doctor: number; reason: string }) =>
  apiClient.post<Appointment>("/appointments/walk-in/", body).then((r) => r.data);
export const runAction = ({ id, action }: { id: number; action: Action }) =>
  apiClient.post<Appointment>(`/appointments/${id}/${action}/`).then((r) => r.data);