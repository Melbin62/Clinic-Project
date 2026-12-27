import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as api from "./api";

export const useBookableDoctors = (department: string) =>
  useQuery({
    queryKey: ["doctors", "bookable", department],
    queryFn: () => api.fetchBookableDoctors(department),
    enabled: !!department,
  });

export const useFreeSlots = (doctor: string, date: string) =>
  useQuery({
    queryKey: ["slots", doctor, date],
    queryFn: () => api.fetchFreeSlots(doctor, date),
    enabled: !!doctor && !!date,
  });

export const useAppointments = (date: string) =>
  useQuery({
    queryKey: ["appointments", date],
    queryFn: () => api.fetchAppointments(date),
    refetchInterval: 30_000,
  });

export const useQueue = () =>
  useQuery({ queryKey: ["appointments", "queue"], queryFn: api.fetchQueue, refetchInterval: 15_000 });

function useRefreshing<TVars, TData>(fn: (v: TVars) => Promise<TData>) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: fn,
    // refresh even after an error, for example when someone else took the slot
    onSettled: () => {
      qc.invalidateQueries({ queryKey: ["appointments"] });
      qc.invalidateQueries({ queryKey: ["slots"] });
    },
  });
}

export const useBook = () => useRefreshing(api.bookAppointment);
export const useWalkIn = () => useRefreshing(api.createWalkIn);
export const useAction = () => useRefreshing(api.runAction);