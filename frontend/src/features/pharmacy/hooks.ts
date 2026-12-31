import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";

export const useList = <T,>(url: string, enabled = true) =>
  useQuery({
    queryKey: ["pharmacy", url],
    enabled,
    queryFn: () =>
      apiClient.get<Paginated<T>>(url, { params: { page_size: 100 } }).then((r) => r.data.results),
  });

export function useSend() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ url, body }: { url: string; body?: object }) =>
      apiClient.post(url, body).then((r) => r.data),
    onSettled: () => qc.invalidateQueries({ queryKey: ["pharmacy"] }),
  });
}