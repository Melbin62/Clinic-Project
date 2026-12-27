import { AxiosError } from "axios";

type ErrorBody = { detail?: string; errors?: Record<string, string | string[]> };

export function errorText(err: unknown): string {
  const data = (err as AxiosError<ErrorBody>).response?.data;
  if (data?.errors) {
    return Object.entries(data.errors)
      .map(([field, messages]) => {
        const text = [messages].flat().join(" ");
        return field === "detail" ? text : `${field}: ${text}`;
      })
      .join(" | ");
  }
  return data?.detail ?? "Something went wrong.";
}