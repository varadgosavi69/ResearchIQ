import { useState, useEffect, useCallback } from 'react'
import { Upload, Trash2, BookOpen, X, FileText } from 'lucide-react'
import { uploadDocument, listDocuments, deleteDocument } from '../api/client'

const TYPE_EMOJI = { pdf: '📄', docx: '📝', doc: '📝', txt: '📃', pptx: '📊' }

export default function Sidebar({ documents, setDocuments }) {
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    listDocuments()
      .then((r) => setDocuments(r.data))
      .catch(() => {})
  }, [])

  const handleUpload = async (files) => {
    if (!files.length) return
    setUploading(true)
    setError(null)

    for (const file of files) {
      try {
        const res = await uploadDocument(file, setProgress)
        setDocuments((prev) => [...prev, res.data])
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

  const handleDelete = async (id) => {
    try {
      await deleteDocument(id)
      setDocuments((prev) => prev.filter((d) => d.id !== id))
    } catch {
      setError('Failed to delete document')
    }
  }

  return (
    <aside className="w-72 flex-shrink-0 bg-slate-900 border-r border-slate-700/60 flex flex-col h-full">
      {/* Logo */}
      <div className="px-5 py-4 border-b border-slate-700/60">
        <div className="flex items-center gap-2">
          <BookOpen size={20} className="text-indigo-400" />
          <span className="text-base font-semibold text-white tracking-tight">ResAI</span>
        </div>
        <p className="text-xs text-slate-500 mt-0.5">Multi-Document Research Assistant</p>
      </div>

      {/* Upload */}
      <div className="px-4 py-4 border-b border-slate-700/60">
        <label
          className={`flex flex-col items-center gap-2 border-2 border-dashed rounded-xl p-5 cursor-pointer transition-all ${
            dragOver
              ? 'border-indigo-400 bg-indigo-950/40'
              : 'border-slate-700 hover:border-slate-500 hover:bg-slate-800/40'
          }`}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
        >
          <Upload size={18} className="text-slate-400" />
          <span className="text-sm text-slate-300 text-center leading-snug">
            {uploading ? `Uploading… ${progress}%` : 'Drop files or click to upload'}
          </span>
          <span className="text-xs text-slate-500">PDF · DOCX · TXT · PPTX</span>
          <input
            type="file"
            multiple
            accept=".pdf,.docx,.doc,.txt,.pptx"
            className="hidden"
            onChange={(e) => handleUpload(Array.from(e.target.files))}
            disabled={uploading}
          />
        </label>

        {error && (
          <div className="mt-2 flex items-start gap-2 text-xs text-red-400 bg-red-950/30 border border-red-900/50 rounded-lg p-2.5">
            <X size={12} className="mt-0.5 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {/* Document List */}
      <div className="flex-1 overflow-y-auto px-4 py-3">
        {documents.length === 0 ? (
          <div className="flex flex-col items-center gap-2 mt-6 text-center">
            <FileText size={28} className="text-slate-700" />
            <p className="text-xs text-slate-600">No documents yet</p>
          </div>
        ) : (
          <ul className="space-y-1.5">
            {documents.map((doc) => (
              <li
                key={doc.id}
                className="flex items-center gap-2.5 bg-slate-800/60 hover:bg-slate-800 rounded-lg px-3 py-2.5 group transition-colors"
              >
                <span className="text-sm flex-shrink-0">{TYPE_EMOJI[doc.file_type] ?? '📄'}</span>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-slate-200 truncate leading-tight">{doc.filename}</p>
                  <p className="text-xs text-slate-500">{doc.chunk_count} chunks</p>
                </div>
                <button
                  onClick={() => handleDelete(doc.id)}
                  className="opacity-0 group-hover:opacity-100 text-slate-600 hover:text-red-400 transition-all"
                  title="Delete"
                >
                  <Trash2 size={13} />
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </aside>
  )
}
