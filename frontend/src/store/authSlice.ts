import { createSlice, PayloadAction } from "@reduxjs/toolkit";

type Status = "loading" | "authenticated" | "anonymous";

interface AuthState {
  status: Status;
  user: { id: number; email: string; full_name: string; phone: string } | null;
  role: string | null;
  permissions: string[];
}

const initialState: AuthState = { status: "loading", user: null, role: null, permissions: [] };

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    setSession(state, action: PayloadAction<{ id: number; email: string; full_name: string; phone: string; role: string | null; permissions: string[] }>) {
      const { role, permissions, ...user } = action.payload;
      state.user = user;
      state.role = role;
      state.permissions = permissions;
      state.status = "authenticated";
    },
    clearSession(state) {
      state.user = null;
      state.role = null;
      state.permissions = [];
      state.status = "anonymous";
    },
  },
});

export const { setSession, clearSession } = authSlice.actions;
export default authSlice.reducer;