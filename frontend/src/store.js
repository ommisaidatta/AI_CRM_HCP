import { configureStore } from '@reduxjs/toolkit'
import interactionReducer from './store/interactionSlice'
import chatReducer from './store/chatSlice'

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
    chat: chatReducer,
  },
})

