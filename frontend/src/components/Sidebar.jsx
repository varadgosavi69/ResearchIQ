import { useState, useEffect, useCallback } from 'react'
import { Upload, Trash2, BookOpen, X, FileText, Plus, MessageSquare } from 'lucide-react'
import { uploadDocument, listDocuments, deleteDocument } from '../api/client'

const TYPE_EMOJI = { pdf: '📄', docx: '📝', doc: '📝', txt: '📃', pptx: '📊' }

export default function Sidebar({ documents, setDocuments, sessions, setSessions, activeSessionId, setActiveSessionId }) {
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    listDocuments().then(r => setDocuments(r.data)).catch(() => {})
  }, [])

  const handleUpload = async (files) => {
    if (!files.length) return
    setUploading(true)
    setError(null)
    for (const file of files) {
      try {
        const res = await uploadDocument(file, setProgress)
        setDocuments(prev => [...prev, res.data])
      } catch (e) {
        setError(e.response?.data?.detail || `Failed to upload ${file.name}`)
      }
    }
    setUploading(false)
    setProgress(0)
  }

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    setDragOver(false)
    handleUpload(Array.from(e.dataTransfer.files))
  }, [])

  const handleDeleteDoc = async (id) => {
    try {
      await deleteDocument(id)
      setDocuments(prev => prev.filter(d => d.id !== id))
    } catch {
      setError('Failed to delete document')
    }
  }

  const newChat = () => {
    const id = crypto.randomUUID()
    setSessions(prev => [{ id, name: 'New Chat', createdAt: new Date().toISOString(), messages: [] }, ...prev])
    setActiveSessionId(id)
  }

  const deleteSession = (id) => {
    setSessions(prev => prev.filter(s => s.id !== id))
    if (activeSessionId === id) setActiveSessionId(null)
  }

  return (
    <aside className="w-72 flex-shrink-0 bg-slate-900 border-r border-slate-700/60 flex flex-col h-full overflow-hidden">
      {/* Logo */}
      <div className="px-5 py-4 border-b border-slate-700/60 flex-shrink-0">
        <div className="flex items-center gap-2">
          <BookOpen size={20} className="text-indigo-400" />
          <span className="text-base font-semibold text-white">ResAI</span>
        </div>
        <p className="text-xs text-slate-500 mt-0.5">Multi-Document Research Assistant</p>
      </div>

      {/* Sessions */}
      <div className="flex flex-col min-h-0 flex-1 overflow-hidden">
        <div className="flex items-center justify-between px-4 pt-3 pb-1.5 flex-shrink-0">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Chats</span>
          <button onClick={newChat} className="flex items-center gap-1 text-xs text-indigo-400 hover:text-indigo-300 transition-colors">
            <Plus size={13} /> New
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-3 pb-2">
          {sessions.length === 0 ? (
            <p className="text-xs text-slate-600 text-center py-3">No chats yet — ask a question to start</p>
          ) : (
            <ul className="space-y-0.5">
              {sessions.map(s => (
                <li key={s.id}>
                  <button
                    onClick={() => setActiveSessionId(s.id)}
                    className={`w-full flex items-center gap-2 rounded-lg px-3 py-2 text-left group/item transition-colors ${
                      activeSessionId === s.id ? 'bg-indigo-600/20 text-indigo-300' : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                    }`}
                  >
                    <MessageSquare size={12} className="flex-shrink-0 opacity-60" />
                    <span className="flex-1 text-xs truncate">{s.name}</span>
                    <span
                      role="button"
                      onClick={e => { e.stopPropagation(); deleteSession(s.id) }}
                      className="opacity-0 group-hover/item:opacity-100 text-slate-600 hover:text-red-400 transition-all"
                    >
                      <X size={12} />
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {/* Documents */}
      <div className="border-t border-slate-700/60 flex flex-col flex-shrink-0" style={{ maxHeight: '46%' }}>
        <div className="flex items-center justify-between px-4 pt-3 pb-1.5 flex-shrink-0">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Documents</span>
          <span className="text-xs text-slate-600">{documents.length}</span>
        </div>

        <div className="px-4 pb-3 flex-shrink-0">
          <label
            className={`flex flex-col items-center gap-1.5 border-2 border-dashed rounded-xl p-4 cursor-pointer transition-all ${
              dragOver ? 'border-indigo-400 bg-indigo-950/40' : 'border-slate-700 hover:border-slate-600'
            }`}
            onDragOver={e => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
          >
            <Upload size={16} className="text-slate-500" />
            <span className="text-xs text-slate-400 text-center">
              {uploading ? `Uploading… ${progress}%` : 'Drop files or click to upload'}
            </span>
            <span className="text-xs text-slate-600">PDF · DOCX · TXT · PPTX</span>
            <input type="file" multiple accept=".pdf,.docx,.doc,.txt,.pptx" className="hidden"
              onChange={e => handleUpload(Array.from(e.target.files))} disabled={uploading} />
          </label>

          {error && (
            <div className="mt-2 flex items-start gap-1.5 text-xs text-red-400 bg-red-950/30 border border-red-900/40 rounded-lg p-2">
              <X size={11} className="mt-0.5 flex-shrink-0" /><span>{error}</span>
            </div>
          )}
        </div>

        <div className="overflow-y-auto px-4 pb-4">
          {documents.length === 0 ? (
            <div className="flex flex-col items-center gap-1.5 py-2">
              <FileText size={22} className="text-slate-700" />
              <p className="text-xs text-slate-600">No documents yet</p>
            </div>
          ) : (
            <ul className="space-y-1">
              {documents.map(doc => (
                <li key={doc.id} className="flex items-center gap-2 bg-slate-800/50 rounded-lg px-2.5 py-2 group/doc">
                  <span className="text-sm flex-shrink-0">{TYPE_EMOJI[doc.file_type] ?? '📄'}</span>
                  <div className="flex-1 min-w-0">
                    <p className="text-xs text-slate-300 truncate">{doc.filename}</p>
                    <p className="text-xs text-slate-600">{doc.chunk_count} chunks</p>
                  </div>
                  <button onClick={() => handleDeleteDoc(doc.id)}
                    className="opacity-0 group-hover/doc:opacity-100 text-slate-600 hover:text-red-400 transition-all">
                    <Trash2 size={12} />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </aside>
  )
}
