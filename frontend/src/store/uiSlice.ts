import { createSlice, PayloadAction } from "@reduxjs/toolkit";

const uiSlice = createSlice({
  name: "ui",
  initialState: { selectedTab: "" as string, filters: {} as Record<string, string> },
  reducers: {
    setTab(state, action: PayloadAction<string>) {
      state.selectedTab = action.payload;
    },
    setFilter(state, action: PayloadAction<{ key: string; value: string }>) {
      state.filters[action.payload.key] = action.payload.value;
    },
  },
});

export const { setTab, setFilter } = uiSlice.actions;
export default uiSlice.reducer;