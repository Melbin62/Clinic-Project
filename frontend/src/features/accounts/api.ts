import { apiClient } from "@/lib/apiClient";
import { NewStaff, Paginated, Role, StaffUser } from "./types";

export const fetchUsers = (page: number) =>
  apiClient.get<Paginated<StaffUser>>("/users/", { params: { page } }).then((r) => r.data);

export const createUser = (body: NewStaff) =>
  apiClient.post<StaffUser>("/users/", body).then((r) => r.data);

export const setUserActive = ({ id, active }: { id: number; active: boolean }) =>
  apiClient.post(`/users/${id}/${active ? "activate" : "deactivate"}/`).then((r) => r.data);

export const fetchRoles = () =>
  apiClient.get<Paginated<Role>>("/roles/").then((r) => r.data.results);