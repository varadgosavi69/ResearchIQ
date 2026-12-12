import { useState, useEffect, useCallback } from 'react'
import { Upload, Trash2, Brain, X, FileText, Menu } from 'lucide-react'
import { uploadDocument, listDocuments, deleteDocument } from '../api/client'
import Navigation from './Navigation'

const TYPE_EMOJI = { pdf: '📄', docx: '📝', doc: '📝', txt: '📃', pptx: '📊' }

export default function Sidebar({ 
  documents, 
  setDocuments, 
  activeView, 
  setActiveView,
  sessions, 
  setSessions, 
  activeSessionId, 
  setActiveSessionId 
}) {
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState(null)
  const [collapsed, setCollapsed] = useState(false)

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

  return (
    <aside className={`${collapsed ? 'w-20' : 'w-72'} flex-shrink-0 bg-slate-900 border-r border-slate-700/60 flex flex-col h-full overflow-hidden transition-all duration-300`}>
      {/* Logo */}
      <div className="px-5 py-4 border-b border-slate-700/60 flex-shrink-0">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center flex-shrink-0">
              <Brain size={18} className="text-white" />
            </div>
            {!collapsed && (
              <div>
                <span className="text-base font-bold text-white">ResearchIQ</span>
                <p className="text-xs text-slate-500">AI Research Assistant</p>
              </div>
            )}
          </div>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="text-slate-500 hover:text-slate-300 transition-colors"
          >
            <Menu size={18} />
          </button>
        </div>
      </div>

      {!collapsed && (
        <>
          {/* Navigation */}
          <div className="flex-1 overflow-y-auto py-4 border-b border-slate-700/60">
            <Navigation activeView={activeView} setActiveView={setActiveView} />
          </div>

          {/* Quick Upload - Only show if papers view is active */}
          {activeView === 'papers' && (
            <div className="px-4 py-3 border-b border-slate-700/60 flex-shrink-0">
              <label
                className={`flex flex-col items-center gap-1.5 border-2 border-dashed rounded-xl p-3 cursor-pointer transition-all ${
                  dragOver ? 'border-indigo-400 bg-indigo-950/40' : 'border-slate-700 hover:border-slate-600'
                }`}
                onDragOver={e => { e.preventDefault(); setDragOver(true) }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
              >
                <Upload size={16} className="text-slate-500" />
                <span className="text-xs text-slate-400 text-center">
                  {uploading ? `${progress}%` : 'Quick Upload'}
                </span>
                <input type="file" multiple accept=".pdf,.docx,.doc,.txt,.pptx" className="hidden"
                  onChange={e => handleUpload(Array.from(e.target.files))} disabled={uploading} />
              </label>

              {error && (
                <div className="mt-2 flex items-start gap-1.5 text-xs text-red-400 bg-red-950/30 border border-red-900/40 rounded-lg p-2">
                  <X size={11} className="mt-0.5 flex-shrink-0" /><span>{error}</span>
                </div>
              )}
            </div>
          )}

          {/* Document Stats */}
          <div className="px-4 py-3 flex-shrink-0">
            <div className="bg-slate-800/50 rounded-lg p-3 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-500">Documents</span>
                <span className="text-sm font-semibold text-white">{documents.length}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-500">Chat Sessions</span>
                <span className="text-sm font-semibold text-white">{sessions.length}</span>
              </div>
            </div>
          </div>
        </>
      )}

      {collapsed && (
        <div className="flex-1 flex flex-col items-center py-4 space-y-3">
          <button
            onClick={() => setActiveView('dashboard')}
            className={`w-10 h-10 rounded-lg flex items-center justify-center transition-colors ${
              activeView === 'dashboard' ? 'bg-indigo-600 text-white' : 'text-slate-500 hover:bg-slate-800'
            }`}
          >
            <Brain size={20} />
          </button>
        </div>
      )}
    </aside>
  )
}
