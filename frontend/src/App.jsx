import { useState } from 'react'
import Sidebar from './components/Sidebar'
import ChatPanel from './components/ChatPanel'
import Dashboard from './components/Dashboard'
import DocumentsPanel from './components/DocumentsPanel'
import EmptyState from './components/EmptyState'
import { FolderKanban, FileStack, GitCompare, Library, Sparkles } from 'lucide-react'

export default function App() {
  const [documents, setDocuments] = useState([])
  const [sessions, setSessions] = useState([])
  const [activeSessionId, setActiveSessionId] = useState(null)
  const [activeView, setActiveView] = useState('dashboard')

  const renderView = () => {
    switch (activeView) {
      case 'dashboard':
        return <Dashboard documents={documents} sessions={sessions} />
      
      case 'papers':
        return <DocumentsPanel documents={documents} setDocuments={setDocuments} />
      
      case 'chat':
        return (
          <ChatPanel
            hasDocuments={documents.length > 0}
            sessions={sessions}
            setSessions={setSessions}
            activeSessionId={activeSessionId}
            setActiveSessionId={setActiveSessionId}
          />
        )
      
      case 'projects':
        return (
          <EmptyState
            icon={FolderKanban}
            title="My Projects"
            description="Organize your research papers into projects. Create collections, set goals, and track your progress."
          />
        )
      
      case 'summarization':
        return (
          <EmptyState
            icon={FileStack}
            title="Summarization"
            description="Generate concise summaries of your research papers. Extract key findings, methodologies, and conclusions."
          />
        )
      
      case 'comparison':
        return (
          <EmptyState
            icon={GitCompare}
            title="Paper Comparison"
            description="Compare multiple research papers side by side. Identify similarities, differences, and complementary insights."
          />
        )
      
      case 'literature':
        return (
          <EmptyState
            icon={Library}
            title="Literature Review"
            description="Generate comprehensive literature reviews from your collection. Automatically synthesize themes and trends."
          />
        )
      
      case 'gaps':
        return (
          <EmptyState
            icon={Sparkles}
            title="Research Gaps"
            description="Identify gaps in the literature and discover potential research opportunities based on your papers."
          />
        )
      
      default:
        return <Dashboard documents={documents} sessions={sessions} />
    }
  }

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950">
      <Sidebar
        documents={documents}
        setDocuments={setDocuments}
        activeView={activeView}
        setActiveView={setActiveView}
        sessions={sessions}
        setSessions={setSessions}
        activeSessionId={activeSessionId}
        setActiveSessionId={setActiveSessionId}
      />
      {renderView()}
    </div>
  )
}
