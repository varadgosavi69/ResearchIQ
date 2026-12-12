import { useState } from 'react'
import { FileText, Trash2, Upload, Search, X } from 'lucide-react'
import { uploadDocument, deleteDocument } from '../api/client'

const TYPE_EMOJI = { pdf: '📄', docx: '📝', doc: '📝', txt: '📃', pptx: '📊' }

export default function DocumentsPanel({ documents, setDocuments }) {
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')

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

  const handleDeleteDoc = async (id) => {
    try {
      await deleteDocument(id)
      setDocuments(prev => prev.filter(d => d.id !== id))
    } catch {
      setError('Failed to delete document')
    }
  }

  const filteredDocs = documents.filter(doc => 
    doc.filename.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-slate-700/60 flex-shrink-0">
        <h1 className="text-2xl font-bold text-white mb-1">Research Papers</h1>
        <p className="text-sm text-slate-400">Manage your uploaded documents</p>
      </div>

      {/* Search and Upload */}
      <div className="px-6 py-4 border-b border-slate-700/60 flex-shrink-0 space-y-3">
        {/* Search */}
        <div className="relative">
          <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            placeholder="Search papers..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-800 border border-slate-700 rounded-lg pl-10 pr-4 py-2 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors"
          />
        </div>

        {/* Upload Area */}
        <label className="flex flex-col items-center gap-2 border-2 border-dashed border-slate-700 hover:border-slate-600 rounded-xl p-6 cursor-pointer transition-all">
          <Upload size={24} className="text-slate-500" />
          <div className="text-center">
            <span className="text-sm text-slate-400">
              {uploading ? `Uploading… ${progress}%` : 'Drop files or click to upload'}
            </span>
            <p className="text-xs text-slate-600 mt-1">PDF · DOCX · TXT · PPTX (max 25MB)</p>
          </div>
          <input
            type="file"
            multiple
            accept=".pdf,.docx,.doc,.txt,.pptx"
            className="hidden"
            onChange={e => handleUpload(Array.from(e.target.files))}
            disabled={uploading}
          />
        </label>

        {error && (
          <div className="flex items-start gap-2 text-xs text-red-400 bg-red-950/30 border border-red-900/40 rounded-lg p-3">
            <X size={14} className="mt-0.5 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {/* Documents List */}
      <div className="flex-1 overflow-y-auto px-6 py-4">
        {filteredDocs.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <FileText size={64} className="text-slate-700 mb-4" />
            <h3 className="text-lg font-semibold text-slate-400 mb-2">
              {searchQuery ? 'No papers found' : 'No papers yet'}
            </h3>
            <p className="text-sm text-slate-600">
              {searchQuery ? 'Try a different search term' : 'Upload your first research paper to get started'}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredDocs.map((doc) => (
              <div key={doc.id} className="bg-slate-800/50 border border-slate-700/60 rounded-xl p-4 hover:border-slate-600 transition-colors group">
                <div className="flex items-start gap-3 mb-3">
                  <span className="text-2xl flex-shrink-0">{TYPE_EMOJI[doc.file_type] ?? '📄'}</span>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-slate-200 line-clamp-2 mb-1">{doc.filename}</h3>
                    <p className="text-xs text-slate-500">
                      {new Date(doc.uploaded_at).toLocaleDateString()}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDeleteDoc(doc.id)}
                    className="opacity-0 group-hover:opacity-100 text-slate-600 hover:text-red-400 transition-all"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <span className="px-2 py-1 bg-slate-900/50 rounded">{doc.chunk_count} chunks</span>
                  <span className="px-2 py-1 bg-slate-900/50 rounded uppercase">{doc.file_type}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Footer Stats */}
      <div className="px-6 py-3 border-t border-slate-700/60 flex-shrink-0">
        <p className="text-xs text-slate-500 text-center">
          {documents.length} {documents.length === 1 ? 'paper' : 'papers'} uploaded
          {searchQuery && ` • ${filteredDocs.length} matching "${searchQuery}"`}
        </p>
      </div>
    </div>
  )
}
