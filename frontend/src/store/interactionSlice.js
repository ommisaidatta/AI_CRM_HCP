import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export const logInteraction = createAsyncThunk(
  'interaction/logInteraction',
  async (payload) => {
    const res = await axios.post(`${API_BASE}/log-interaction`, payload)
    return res.data
  },
)

const initialState = {
  form: {
    hcp_name: '',
    date: '',
    time: '',
    interaction_type: '',
    topics: '',
    materials_shared: '',
    interest: '',
    outcome: '',
    notes: '',
  },
  lastInteractionId: null,
  status: 'idle',
  error: null,
}

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setFormField(state, action) {
      const { name, value } = action.payload
      state.form[name] = value
    },
    resetForm(state) {
      state.form = initialState.form
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(logInteraction.pending, (state) => {
        state.status = 'loading'
        state.error = null
      })
      .addCase(logInteraction.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.lastInteractionId = action.payload.id
      })
      .addCase(logInteraction.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error?.message || 'Failed to log interaction'
      })
  },
})

export const { setFormField, resetForm } = interactionSlice.actions
export default interactionSlice.reducer

