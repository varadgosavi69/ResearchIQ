import { useState, useRef, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'
import Message from './Message'
import { queryDocuments } from '../api/client'

export default function ChatPanel({ hasDocuments }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const submit = async (e) => {
    e.preventDefault()
    const question = input.trim()
    if (!question || loading) return

    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)

    try {
      const res = await queryDocuments(question)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: res.data.answer, citations: res.data.citations },
      ])
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: e.response?.data?.detail ?? 'Something went wrong. Please try again.',
          citations: [],
          isError: true,
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex-1 flex flex-col h-full min-w-0">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-5">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center select-none">
            <div className="text-5xl mb-5">🔍</div>
            <h2 className="text-xl font-semibold text-slate-300">Ask your documents anything</h2>
            <p className="text-slate-500 mt-2 text-sm max-w-sm">
              {hasDocuments
                ? 'Type a question below. Answers will include citations from your documents.'
                : 'Upload PDFs, DOCX files, or text files on the left to get started.'}
            </p>
          </div>
        ) : (
          messages.map((msg, i) => <Message key={i} message={msg} />)
        )}

        {loading && (
          <div className="flex items-center gap-2.5 text-slate-400">
            <Loader2 size={16} className="animate-spin" />
            <span className="text-sm">Searching documents…</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input Bar */}
      <div className="border-t border-slate-700/60 px-6 py-4">
        <form onSubmit={submit} className="flex gap-3">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              hasDocuments
                ? 'Ask a question about your documents…'
                : 'Upload documents first…'
            }
            disabled={!hasDocuments || loading}
            className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors disabled:opacity-40"
          />
          <button
            type="submit"
            disabled={!input.trim() || !hasDocuments || loading}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-800 disabled:text-slate-600 text-white rounded-xl px-4 py-3 transition-colors"
          >
            <Send size={17} />
          </button>
        </form>
      </div>
    </div>
  )
}
