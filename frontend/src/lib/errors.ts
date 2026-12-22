import { AxiosError } from "axios";

export function errorText(err: unknown): string {
  const data = (err as AxiosError<{ detail?: string; errors?: Record<string, string[]> }>).response?.data;
  if (data?.errors) {
    return Object.entries(data.errors)
      .map(([field, messages]) => `${field}: ${messages.join(" ")}`)
      .join(" | ");
  }
  return data?.detail ?? "Something went wrong.";
}