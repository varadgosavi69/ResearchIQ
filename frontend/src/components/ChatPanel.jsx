import { useState, useRef, useEffect, useCallback } from 'react'
import { Send, Loader2, Plus } from 'lucide-react'
import Message from './Message'
import { streamQuery } from '../api/client'

export default function ChatPanel({ hasDocuments, sessions, setSessions, activeSessionId, setActiveSessionId }) {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)
  const textareaRef = useRef(null)

  const activeSession = sessions.find(s => s.id === activeSessionId)
  const messages = activeSession?.messages ?? []

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length, messages[messages.length - 1]?.content])

  useEffect(() => {
    const ta = textareaRef.current
    if (!ta) return
    ta.style.height = 'auto'
    ta.style.height = Math.min(ta.scrollHeight, 160) + 'px'
  }, [input])

  const getOrCreateSession = useCallback(() => {
    if (activeSessionId) return activeSessionId
    const id = crypto.randomUUID()
    setSessions(prev => [{ id, name: 'New Chat', createdAt: new Date().toISOString(), messages: [] }, ...prev])
    setActiveSessionId(id)
    return id
  }, [activeSessionId, setSessions, setActiveSessionId])

  const submit = useCallback(async (e) => {
    e?.preventDefault()
    const question = input.trim()
    if (!question || loading) return

    setInput('')
    const sid = getOrCreateSession()
    const msgId = Date.now()

    setSessions(prev => prev.map(s => s.id === sid ? {
      ...s,
      messages: [
        ...s.messages,
        { id: msgId - 1, role: 'user', content: question, timestamp: new Date().toISOString() },
        { id: msgId, role: 'assistant', content: '', citations: [], timestamp: new Date().toISOString(), streaming: true },
      ],
    } : s))

    setLoading(true)

    const history = (activeSession?.messages ?? []).map(m => ({ role: m.role, content: m.content }))

    await streamQuery(
      question,
      history,
      5,
      (token) => {
        setSessions(prev => prev.map(s => s.id === sid ? {
          ...s,
          messages: s.messages.map(m => m.id === msgId ? { ...m, content: m.content + token } : m),
        } : s))
      },
      (citations) => {
        setSessions(prev => prev.map(s => {
          if (s.id !== sid) return s
          const name = s.name === 'New Chat'
            ? question.slice(0, 48) + (question.length > 48 ? '…' : '')
            : s.name
          return {
            ...s,
            name,
            messages: s.messages.map(m => m.id === msgId ? { ...m, citations, streaming: false } : m),
          }
        }))
        setLoading(false)
      },
      (error) => {
        setSessions(prev => prev.map(s => s.id === sid ? {
          ...s,
          messages: s.messages.map(m => m.id === msgId ? { ...m, content: error, isError: true, streaming: false } : m),
        } : s))
        setLoading(false)
      },
    )
  }, [input, loading, activeSession, getOrCreateSession, setSessions])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit() }
  }

  const newChat = () => {
    const id = crypto.randomUUID()
    setSessions(prev => [{ id, name: 'New Chat', createdAt: new Date().toISOString(), messages: [] }, ...prev])
    setActiveSessionId(id)
  }

  return (
    <div className="flex-1 flex flex-col h-full min-w-0">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700/60 flex-shrink-0 bg-slate-900/50">
        <div>
          <h2 className="text-lg font-semibold text-slate-200 truncate">
            {activeSession?.name ?? 'Research Chat'}
          </h2>
          <p className="text-xs text-slate-500">Ask questions about your research papers</p>
        </div>
        <button onClick={newChat}
          className="flex items-center gap-2 px-3 py-2 text-xs text-slate-400 hover:text-slate-200 bg-slate-800 hover:bg-slate-700 rounded-lg transition-colors flex-shrink-0">
          <Plus size={14} /> New chat
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-5">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center select-none px-4">
            <div className="w-20 h-20 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center mb-6">
              <span className="text-4xl">🔍</span>
            </div>
            <h2 className="text-2xl font-bold text-slate-200 mb-3">Ask Your Research Questions</h2>
            <p className="text-slate-400 max-w-md text-sm leading-relaxed">
              {hasDocuments
                ? 'Upload research papers and ask questions to get insights backed by citations from your documents.'
                : 'Upload documents on the left to get started with your research assistant.'}
            </p>
            {hasDocuments && (
              <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl">
                <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4 text-left">
                  <p className="text-xs text-slate-400">Example question:</p>
                  <p className="text-sm text-slate-300 mt-1">"What are the main findings?"</p>
                </div>
                <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4 text-left">
                  <p className="text-xs text-slate-400">Example question:</p>
                  <p className="text-sm text-slate-300 mt-1">"Summarize the methodology"</p>
                </div>
              </div>
            )}
          </div>
        ) : (
          messages.map(msg => <Message key={msg.id} message={msg} />)
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t border-slate-700/60 px-6 py-4 flex-shrink-0">
        <form onSubmit={submit} className="flex gap-3 items-end">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={hasDocuments ? 'Ask a question… (Enter to send, Shift+Enter for new line)' : 'Upload documents first…'}
            disabled={!hasDocuments || loading}
            rows={1}
            className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors disabled:opacity-40 resize-none"
          />
          <button type="submit" disabled={!input.trim() || !hasDocuments || loading}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-800 disabled:text-slate-600 text-white rounded-xl px-4 py-3 transition-colors flex-shrink-0">
            {loading ? <Loader2 size={17} className="animate-spin" /> : <Send size={17} />}
          </button>
        </form>
        <p className="text-xs text-slate-600 mt-2 text-center">
          Answers are grounded in your uploaded documents
        </p>
      </div>
    </div>
  )
}
