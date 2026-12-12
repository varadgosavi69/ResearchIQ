import { 
  LayoutDashboard, 
  FolderKanban, 
  FileText, 
  MessageSquare, 
  FileStack, 
  GitCompare, 
  Library, 
  Sparkles 
} from 'lucide-react'

const navItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'projects', label: 'My Projects', icon: FolderKanban },
  { id: 'papers', label: 'Research Papers', icon: FileText },
  { id: 'chat', label: 'Research Chat', icon: MessageSquare, badge: 'Active' },
  { id: 'summarization', label: 'Summarization', icon: FileStack, comingSoon: true },
  { id: 'comparison', label: 'Paper Comparison', icon: GitCompare, comingSoon: true },
  { id: 'literature', label: 'Literature Review', icon: Library, comingSoon: true },
  { id: 'gaps', label: 'Research Gaps', icon: Sparkles, comingSoon: true },
]

export default function Navigation({ activeView, setActiveView }) {
  return (
    <nav className="px-3 py-2">
      <ul className="space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = activeView === item.id
          
          return (
            <li key={item.id}>
              <button
                onClick={() => setActiveView(item.id)}
                disabled={item.comingSoon}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/50'
                    : item.comingSoon
                    ? 'text-slate-600 cursor-not-allowed'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                }`}
              >
                <Icon size={18} className="flex-shrink-0" />
                <span className="flex-1 text-left">{item.label}</span>
                {item.badge && (
                  <span className="px-1.5 py-0.5 text-xs font-semibold bg-green-500/20 text-green-400 rounded">
                    {item.badge}
                  </span>
                )}
                {item.comingSoon && (
                  <span className="px-1.5 py-0.5 text-xs font-medium bg-slate-800 text-slate-600 rounded">
                    Soon
                  </span>
                )}
              </button>
            </li>
          )
        })}
      </ul>
    </nav>
  )
}
