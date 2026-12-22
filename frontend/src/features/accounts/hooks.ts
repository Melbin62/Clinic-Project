import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createUser, fetchRoles, fetchUsers, setUserActive } from "./api";

export const useUsers = (page: number) =>
  useQuery({ queryKey: ["users", page], queryFn: () => fetchUsers(page), placeholderData: keepPreviousData });

export const useRoles = () => useQuery({ queryKey: ["roles"], queryFn: fetchRoles });

export function useCreateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: createUser,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useSetUserActive() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: setUserActive,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}