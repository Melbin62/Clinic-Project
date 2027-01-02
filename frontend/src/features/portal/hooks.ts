import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import { Paginated } from "@/features/accounts/types";

export const useGet = <T,>(url: string) =>
  useQuery({ queryKey: ["portal", url], queryFn: () => apiClient.get<T>(url).then((r) => r.data) });

export const useList = <T,>(url: string) =>
  useQuery({
    queryKey: ["portal", "list", url],
    queryFn: () =>
      apiClient.get<Paginated<T>>(url, { params: { page_size: 100 } }).then((r) => r.data.results),
  });

export function useSend() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ url, body, method = "post" }: { url: string; body?: object; method?: "post" | "patch" }) =>
      apiClient.request({ url, method, data: body }).then((r) => r.data),
    onSettled: () => qc.invalidateQueries(),
  });
}

export async function saveFile(url: string, name: string) {
  const res = await apiClient.get(url, { responseType: "blob" });
  const ext = res.data.type.includes("pdf") ? "pdf" : res.data.type.includes("png") ? "png" : "jpg";
  const link = document.createElement("a");
  link.href = URL.createObjectURL(res.data);
  link.download = `${name}.${ext}`;
  link.click();
  URL.revokeObjectURL(link.href);
}