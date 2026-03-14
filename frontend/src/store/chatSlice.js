import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export const sendChat = createAsyncThunk(
  'chat/sendChat',
  async ({ message }) => {
    const res = await axios.post(`${API_BASE}/chat`, { message })
    return res.data
  },
)

const initialState = {
  messages: [],
  status: 'idle',
  error: null,
}

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: 'user', content: action.payload })
    },
    addAssistantMessage(state, action) {
      state.messages.push({ role: 'assistant', content: action.payload })
    },
    clearChat(state) {
      state.messages = []
      state.status = 'idle'
      state.error = null
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChat.pending, (state) => {
        state.status = 'loading'
        state.error = null
      })
      .addCase(sendChat.fulfilled, (state, action) => {
        state.status = 'succeeded'
        const reply = action.payload.reply
        let structured = null
        try {
          const parsed = JSON.parse(reply)
          if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
            structured = parsed
          }
        } catch (e) {
          // plain text reply
        }
        state.messages.push({
          role: 'assistant',
          content: reply,
          structured,
        })
      })
      .addCase(sendChat.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error?.message || 'Chat request failed'
        state.messages.push({
          role: 'assistant',
          content: 'There was an error talking to the AI agent.',
        })
      })
  },
})

export const { addUserMessage, addAssistantMessage, clearChat } = chatSlice.actions
export default chatSlice.reducer

