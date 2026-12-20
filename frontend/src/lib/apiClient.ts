import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";
import { store } from "@/store";
import { clearSession } from "@/store/authSlice";

const config = {
  withCredentials: true,
  headers: { "X-Requested-With": "XMLHttpRequest" },
};

export const apiClient = axios.create({ baseURL: "/api", ...config });

let refreshing: Promise<unknown> | null = null;

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined;
    const url = original?.url ?? "";
    const skip = ["/auth/login/", "/auth/refresh/", "/auth/logout/"].some((p) => url.includes(p));

    if (error.response?.status === 401 && original && !original._retry && !skip) {
      original._retry = true;
      try {
        // one refresh call, even when many requests fail together
        refreshing = refreshing ?? axios.post("/api/auth/refresh/", null, config).finally(() => (refreshing = null));
        await refreshing;
        return apiClient(original);
      } catch {
        store.dispatch(clearSession());
      }
    }
    return Promise.reject(error);
  }
);