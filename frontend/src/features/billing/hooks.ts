import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";

export const useGet = <T,>(url: string, enabled = true) =>
  useQuery({
    queryKey: ["billing", url],
    enabled,
    queryFn: () => apiClient.get<T>(url).then((r) => r.data),
  });

export const useList = <T,>(url: string) =>
  useQuery({
    queryKey: ["billing", "list", url],
    queryFn: () =>
      apiClient.get<Paginated<T>>(url, { params: { page_size: 100 } }).then((r) => r.data.results),
  });

export function useSend() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ url, body, method = "post" }: { url: string; body?: object; method?: "post" | "patch" }) =>
      apiClient.request({ url, method, data: body }).then((r) => r.data),
    onSettled: () => qc.invalidateQueries({ queryKey: ["billing"] }),
  });
}