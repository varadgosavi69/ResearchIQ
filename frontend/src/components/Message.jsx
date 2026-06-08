import { useState } from 'react'
import { ChevronDown, ChevronUp, FileText } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

export default function Message({ message }) {
  const [expanded, setExpanded] = useState(false)
  const isUser = message.role === 'user'

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="bg-indigo-600 text-white rounded-2xl rounded-tr-sm px-4 py-2.5 max-w-xl text-sm">
          {message.content}
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-2 max-w-3xl">
      <div
        className={`bg-slate-800 rounded-2xl rounded-tl-sm px-4 py-3 text-sm ${
          message.isError ? 'border border-red-800/60 text-red-400' : 'text-slate-200'
        }`}
      >
        <ReactMarkdown className="prose prose-sm prose-invert max-w-none">
          {message.content}
        </ReactMarkdown>
      </div>

      {message.citations?.length > 0 && (
        <div className="pl-1">
          <button
            onClick={() => setExpanded((v) => !v)}
            className="flex items-center gap-1.5 text-xs text-indigo-400 hover:text-indigo-300 transition-colors"
          >
            {expanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
            {message.citations.length} source{message.citations.length !== 1 ? 's' : ''}
          </button>

          {expanded && (
            <div className="mt-2 space-y-2">
              {message.citations.map((cite, i) => (
                <div
                  key={i}
                  className="bg-slate-900 border border-slate-700/60 rounded-xl px-3 py-2.5"
                >
                  <div className="flex items-center gap-1.5 mb-1.5">
                    <FileText size={12} className="text-indigo-400 flex-shrink-0" />
                    <span className="text-xs font-medium text-slate-300 truncate">{cite.document}</span>
                    {cite.page != null && (
                      <span className="text-xs text-slate-500 flex-shrink-0">· p. {cite.page}</span>
                    )}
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
