import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";
import { Department, Doctor, Leave, LeaveResult, NewDoctor, Schedule } from "./types";

const get = <T,>(url: string, params?: object) => apiClient.get<T>(url, { params }).then((r) => r.data);

export const fetchDepartments = () =>
  get<Paginated<Department>>("/departments/", { page_size: 100 }).then((d) => d.results);
export const createDepartment = (body: { name: string; description: string }) =>
  apiClient.post<Department>("/departments/", body).then((r) => r.data);
export const setDepartmentActive = ({ id, active }: { id: number; active: boolean }) =>
  apiClient.patch(`/departments/${id}/`, { is_active: active }).then((r) => r.data);

export const fetchDoctors = (page: number) => get<Paginated<Doctor>>("/doctors/", { page });
export const fetchDoctor = (id: number) => get<Doctor>(`/doctors/${id}/`);
export const createDoctor = (body: NewDoctor) => apiClient.post<Doctor>("/doctors/", body).then((r) => r.data);

export const fetchSchedules = (id: number) =>
  get<Paginated<Schedule>>(`/doctors/${id}/schedules/`, { page_size: 100 }).then((d) => d.results);
export const addSchedule = ({ doctorId, ...body }: Omit<Schedule, "id"> & { doctorId: number }) =>
  apiClient.post(`/doctors/${doctorId}/schedules/`, body).then((r) => r.data);
export const deleteSchedule = (id: number) => apiClient.delete(`/schedules/${id}/`);

export const fetchLeaves = (id: number) =>
  get<Paginated<Leave>>(`/doctors/${id}/leaves/`, { page_size: 100 }).then((d) => d.results);
export const addLeave = ({ doctorId, ...body }: Omit<Leave, "id"> & { doctorId: number }) =>
  apiClient.post<LeaveResult>(`/doctors/${doctorId}/leaves/`, body).then((r) => r.data);
export const deleteLeave = (id: number) => apiClient.delete(`/leaves/${id}/`);

export const generateSlots = (body: { doctor: number; date_from: string; date_to: string }) =>
  apiClient.post<{ created: number }>("/slots/generate/", body).then((r) => r.data);