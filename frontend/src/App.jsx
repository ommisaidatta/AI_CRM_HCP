import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import './App.css'

import { setFormField, logInteraction } from './store/interactionSlice'
import { addUserMessage, sendChat as sendChatThunk } from './store/chatSlice'

function App() {
  const dispatch = useDispatch()
  const form = useSelector((s) => s.interaction.form)
  const interactionStatus = useSelector((s) => s.interaction.status)
  const lastInteractionId = useSelector((s) => s.interaction.lastInteractionId)

  const [chatInput, setChatInput] = useState('')
  const [formMessage, setFormMessage] = useState(null)
  const [formMessageType, setFormMessageType] = useState('success')
  const chatMessages = useSelector((s) => s.chat.messages)
  const chatStatus = useSelector((s) => s.chat.status)

  const handleChange = (e) => {
    const { name, value } = e.target
    dispatch(setFormField({ name, value }))
  }

  const submitForm = async (e) => {
    e.preventDefault()
    try {
      const payload = {
        ...form,
        date: form.date,
        time: form.time,
      }
      await dispatch(logInteraction(payload)).unwrap()
      setFormMessage('Interaction logged successfully.')
      setFormMessageType('success')
    } catch (err) {
      console.error(err)
      setFormMessage('Failed to log interaction. Please try again.')
      setFormMessageType('error')
    }
  }

  const handleSendChat = async () => {
    if (!chatInput.trim()) return
    dispatch(addUserMessage(chatInput))
    setChatInput('')
    try {
      const messageWithContext =
        lastInteractionId != null
          ? `${chatInput}\n\n(Last interaction id: ${lastInteractionId})`
          : chatInput
      await dispatch(sendChatThunk({ message: messageWithContext })).unwrap()
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>AI-First CRM – HCP Log Interaction</h1>
        <p>
          Log HCP interactions using a structured form or a conversational AI
          assistant.
        </p>
      </header>

      <main className="app-main">
        <section className="card">
          <h2>Structured Interaction Form</h2>
          {formMessage && (
            <div
              className={`banner ${
                formMessageType === 'success' ? 'banner-success' : 'banner-error'
              }`}
            >
              {formMessage}
            </div>
          )}
          <form className="form-grid" onSubmit={submitForm}>
            <label>
              HCP Name
              <input
                name="hcp_name"
                value={form.hcp_name}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Date
              <input
                type="date"
                name="date"
                value={form.date}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Time
              <input
                type="time"
                name="time"
                value={form.time}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Interaction Type
              <input
                name="interaction_type"
                value={form.interaction_type}
                onChange={handleChange}
                placeholder="In-person, virtual, phone, etc."
                required
              />
            </label>

            <label className="full-width">
              Topics Discussed
              <textarea
                name="topics"
                value={form.topics}
                onChange={handleChange}
                rows={2}
                required
              />
            </label>

            <label className="full-width">
              Materials Shared
              <textarea
                name="materials_shared"
                value={form.materials_shared}
                onChange={handleChange}
                rows={2}
              />
            </label>

            <label>
              Interest Level
              <input
                name="interest"
                value={form.interest}
                onChange={handleChange}
                placeholder="Low / Medium / High"
              />
            </label>

            <label>
              Outcome
              <input
                name="outcome"
                value={form.outcome}
                onChange={handleChange}
                placeholder="Samples shared, next meeting, etc."
              />
            </label>

            <label className="full-width">
              Notes
              <textarea
                name="notes"
                value={form.notes}
                onChange={handleChange}
                rows={3}
              />
            </label>

            <div className="form-actions">
              <button type="submit" disabled={interactionStatus === 'loading'}>
                {interactionStatus === 'loading' ? 'Saving...' : 'Log Interaction'}
              </button>
              {lastInteractionId != null && (
                <span className="meta">
                  Last interaction ID: {lastInteractionId}
                </span>
              )}
            </div>
          </form>
        </section>

        <section className="card">
          <h2>Conversational AI Logger</h2>
          <div className="chat-box">
            <div className="chat-messages">
              {chatMessages.map((m, idx) => (
                <div
                  key={idx}
                  className={`chat-message ${
                    m.role === 'user' ? 'user' : 'assistant'
                  }`}
                >
                  <div className="chat-role">
                    {m.role === 'user' ? 'You' : 'AI'}
                  </div>
                  <div className="chat-content">
                    {m.structured ? (
                      <div className="structured-summary">
                        <div>
                          <strong>Doctor:</strong> {m.structured.doctor_name}
                        </div>
                        <div>
                          <strong>Clinic:</strong> {m.structured.clinic}
                        </div>
                        <div>
                          <strong>Topic:</strong> {m.structured.topic}
                        </div>
                        <div>
                          <strong>Interest:</strong> {m.structured.interest_level}
                        </div>
                        <div>
                          <strong>Outcome:</strong> {m.structured.outcome}
                        </div>
                        <div>
                          <strong>Follow-up:</strong> {m.structured.follow_up}
                        </div>
                      </div>
                    ) : (
                      m.content
                    )}
                  </div>
                </div>
              ))}
              {chatMessages.length === 0 && (
                <div className="chat-placeholder">
                  Start by describing your interaction in natural language. The
                  AI agent can also use tools like log, edit, and list
                  interactions.
                </div>
              )}
            </div>
            <div className="chat-input-row">
              <textarea
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Describe your HCP interaction or ask the AI to log/edit it for you..."
                rows={2}
              />
              <div className="chat-input-actions">
                <button onClick={handleSendChat} disabled={chatStatus === 'loading'}>
                  {chatStatus === 'loading' ? 'Thinking...' : 'Send'}
                </button>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}

export default App
