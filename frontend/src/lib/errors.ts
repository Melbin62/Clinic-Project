import { AxiosError } from "axios";

const flatten = (v: unknown): string[] => {
  if (typeof v === "string") return [v];
  if (Array.isArray(v)) return v.flatMap(flatten);
  return Object.entries(v as object).flatMap(([k, x]) => flatten(x).map((t) => `${k}: ${t}`));
};

export function errorText(err: unknown): string {
  const data = (err as AxiosError<{ detail?: string; errors?: object }>).response?.data;
  if (data?.errors) {
    return Object.entries(data.errors)
      .flatMap(([field, v]) =>
        flatten(v).map((t) => (["detail", "non_field_errors"].includes(field) ? t : `${field}: ${t}`)))
      .join(" | ");
  }
  return data?.detail ?? "Something went wrong.";
}