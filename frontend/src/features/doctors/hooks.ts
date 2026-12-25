import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as api from "./api";

export const useDepartments = () => useQuery({ queryKey: ["departments"], queryFn: api.fetchDepartments });
export const useDoctors = (page: number) =>
  useQuery({ queryKey: ["doctors", page], queryFn: () => api.fetchDoctors(page), placeholderData: keepPreviousData });
export const useDoctor = (id: number) => useQuery({ queryKey: ["doctor", id], queryFn: () => api.fetchDoctor(id) });
export const useSchedules = (id: number) => useQuery({ queryKey: ["schedules", id], queryFn: () => api.fetchSchedules(id) });
export const useLeaves = (id: number) => useQuery({ queryKey: ["leaves", id], queryFn: () => api.fetchLeaves(id) });

function useInvalidating<TVars, TData>(fn: (v: TVars) => Promise<TData>, keys: unknown[][]) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: fn,
    onSuccess: () => keys.forEach((queryKey) => qc.invalidateQueries({ queryKey })),
  });
}

export const useCreateDepartment = () => useInvalidating(api.createDepartment, [["departments"]]);
export const useSetDepartmentActive = () => useInvalidating(api.setDepartmentActive, [["departments"]]);
export const useCreateDoctor = () => useInvalidating(api.createDoctor, [["doctors"]]);
export const useAddSchedule = () => useInvalidating(api.addSchedule, [["schedules"]]);
export const useDeleteSchedule = () => useInvalidating(api.deleteSchedule, [["schedules"]]);
export const useAddLeave = () => useInvalidating(api.addLeave, [["leaves"]]);
export const useDeleteLeave = () => useInvalidating(api.deleteLeave, [["leaves"]]);
export const useGenerateSlots = () => useMutation({ mutationFn: api.generateSlots });