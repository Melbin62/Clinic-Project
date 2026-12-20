"use client";
import { useEffect } from "react";
import { Provider } from "react-redux";
import { QueryClientProvider } from "@tanstack/react-query";
import { store } from "@/store";
import { queryClient } from "@/lib/queryClient";
import { bootstrapSession } from "@/lib/auth";

export default function Providers({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    bootstrapSession();
  }, []);

  return (
    <Provider store={store}>
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    </Provider>
  );
}