import { createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { emptyForm, type InteractionForm } from "../../types";

interface InteractionState {
  form: InteractionForm;
  /** field names updated by the most recent chat turn - drives the highlight animation */
  lastUpdatedFields: string[];
  isSaving: boolean;
  savedSuccessfully: boolean;
}

const initialState: InteractionState = {
  form: emptyForm,
  lastUpdatedFields: [],
  isSaving: false,
  savedSuccessfully: false,
};

function diffFields(prev: InteractionForm, next: InteractionForm): string[] {
  return (Object.keys(next) as (keyof InteractionForm)[]).filter(
    (key) => JSON.stringify(prev[key]) !== JSON.stringify(next[key])
  );
}

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    patchForm(state, action: PayloadAction<InteractionForm>) {
      state.lastUpdatedFields = diffFields(state.form, action.payload);
      state.form = action.payload;
      state.savedSuccessfully = false;
    },
    resetForm(state) {
      state.form = emptyForm;
      state.lastUpdatedFields = [];
      state.savedSuccessfully = false;
    },
    setSaving(state, action: PayloadAction<boolean>) {
      state.isSaving = action.payload;
    },
    setSaved(state, action: PayloadAction<boolean>) {
      state.savedSuccessfully = action.payload;
    },
  },
});

export const { patchForm, resetForm, setSaving, setSaved } = interactionSlice.actions;
export default interactionSlice.reducer;
