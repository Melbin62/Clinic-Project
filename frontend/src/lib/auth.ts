import { apiClient } from "./apiClient";
import { store } from "@/store";
import { clearSession, setSession } from "@/store/authSlice";
import { queryClient } from "./queryClient";

export async function loadSession() {
  const { data } = await apiClient.get("/auth/me/");
  store.dispatch(setSession(data));
  return data as { role: string | null };
}

export async function login(email: string, password: string) {
  queryClient.clear();
  await apiClient.post("/auth/login/", { email, password });
  return loadSession();
}

export async function logout() {
  queryClient.clear();
  try {
    await apiClient.post("/auth/logout/");
  } catch {
    /* ignore */
  }
  store.dispatch(clearSession());
}

export async function bootstrapSession() {
  try {
    await loadSession();
  } catch {
    store.dispatch(clearSession());
  }
}