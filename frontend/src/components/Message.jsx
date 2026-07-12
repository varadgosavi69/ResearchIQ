import { useState } from 'react'
import { ChevronDown, ChevronUp, FileText, Copy, Check } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

export default function Message({ message }) {
  const [expanded, setExpanded] = useState(false)
  const [copied, setCopied] = useState(false)
  const isUser = message.role === 'user'

  const copy = async () => {
    await navigator.clipboard.writeText(message.content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="bg-indigo-600 text-white rounded-2xl rounded-tr-sm px-4 py-2.5 max-w-xl text-sm leading-relaxed">
          {message.content}
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-1.5 max-w-3xl group/msg">
      <div className={`relative bg-slate-800 rounded-2xl rounded-tl-sm px-4 py-3 text-sm ${
        message.isError ? 'border border-red-800/60 text-red-400' : 'text-slate-200'
      }`}>
        {message.content ? (
          <ReactMarkdown className="prose prose-sm prose-invert max-w-none">
            {message.content}
          </ReactMarkdown>
        ) : (
          <span className="text-slate-500 text-xs">Thinking…</span>
        )}

        {message.streaming && (
          <span className="inline-block w-1.5 h-[1.1em] bg-indigo-400 ml-0.5 animate-pulse rounded-sm align-middle" />
        )}

        {!message.streaming && !message.isError && message.content && (
          <button onClick={copy} title="Copy answer"
            className="absolute top-2.5 right-2.5 opacity-0 group-hover/msg:opacity-100 text-slate-500 hover:text-slate-300 transition-all">
            {copied ? <Check size={13} className="text-green-400" /> : <Copy size={13} />}
          </button>
        )}
      </div>

      {!message.streaming && message.citations?.length > 0 && (
        <div className="pl-1">
          <button onClick={() => setExpanded(v => !v)}
            className="flex items-center gap-1.5 text-xs text-indigo-400 hover:text-indigo-300 transition-colors">
            {expanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
            {message.citations.length} source{message.citations.length !== 1 ? 's' : ''}
          </button>

          {expanded && (
            <div className="mt-2 space-y-2">
              {message.citations.map((cite, i) => (
                <div key={i} className="bg-slate-900 border border-slate-700/60 rounded-xl px-3 py-2.5">
                  <div className="flex items-center gap-1.5 mb-1.5">
                    <FileText size={12} className="text-indigo-400 flex-shrink-0" />
                    <span className="text-xs font-medium text-slate-300 truncate">{cite.document}</span>
                    {cite.page != null && <span className="text-xs text-slate-500 flex-shrink-0">· p. {cite.page}</span>}
                  </div>
                  <p className="text-xs text-slate-400 leading-relaxed">{cite.excerpt}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
