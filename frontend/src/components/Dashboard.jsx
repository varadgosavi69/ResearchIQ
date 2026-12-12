import { FileText, MessageSquare, Upload, TrendingUp } from 'lucide-react'

export default function Dashboard({ documents, sessions }) {
  const stats = [
    { 
      label: 'Research Papers', 
      value: documents.length, 
      icon: FileText, 
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10'
    },
    { 
      label: 'Chat Sessions', 
      value: sessions.length, 
      icon: MessageSquare, 
      color: 'text-green-400',
      bgColor: 'bg-green-500/10'
    },
    { 
      label: 'Total Questions', 
      value: sessions.reduce((acc, s) => acc + s.messages.filter(m => m.role === 'user').length, 0), 
      icon: TrendingUp, 
      color: 'text-purple-400',
      bgColor: 'bg-purple-500/10'
    },
  ]

  const recentPapers = documents.slice(0, 5)
  const recentActivity = sessions
    .flatMap(s => s.messages.map(m => ({ ...m, sessionName: s.name })))
    .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
    .slice(0, 5)

  return (
    <div className="flex-1 overflow-y-auto p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Welcome to ResearchIQ</h1>
          <p className="text-slate-400">Your AI-powered research assistant for exploring and analyzing academic papers</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {stats.map((stat) => {
            const Icon = stat.icon
            return (
              <div key={stat.label} className="bg-slate-800/50 border border-slate-700/60 rounded-xl p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm font-medium text-slate-400">{stat.label}</span>
                  <div className={`p-2 rounded-lg ${stat.bgColor}`}>
                    <Icon size={20} className={stat.color} />
                  </div>
                </div>
                <div className="text-3xl font-bold text-white">{stat.value}</div>
              </div>
            )
          })}
        </div>

        {/* Recent Papers & Activity */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Papers */}
          <div className="bg-slate-800/50 border border-slate-700/60 rounded-xl p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-white">Recent Papers</h2>
              <FileText size={18} className="text-slate-500" />
            </div>
            {recentPapers.length === 0 ? (
              <div className="text-center py-8">
                <Upload size={48} className="mx-auto text-slate-700 mb-3" />
                <p className="text-sm text-slate-500">No papers uploaded yet</p>
                <p className="text-xs text-slate-600 mt-1">Upload your first paper to get started</p>
              </div>
            ) : (
              <ul className="space-y-3">
                {recentPapers.map((doc) => (
                  <li key={doc.id} className="flex items-start gap-3 p-3 bg-slate-900/50 rounded-lg">
                    <FileText size={16} className="text-indigo-400 mt-0.5 flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-slate-300 font-medium truncate">{doc.filename}</p>
                      <p className="text-xs text-slate-500 mt-0.5">
                        {doc.chunk_count} chunks • {new Date(doc.uploaded_at).toLocaleDateString()}
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Recent Activity */}
          <div className="bg-slate-800/50 border border-slate-700/60 rounded-xl p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-white">Recent Activity</h2>
              <MessageSquare size={18} className="text-slate-500" />
            </div>
            {recentActivity.length === 0 ? (
              <div className="text-center py-8">
                <MessageSquare size={48} className="mx-auto text-slate-700 mb-3" />
                <p className="text-sm text-slate-500">No activity yet</p>
                <p className="text-xs text-slate-600 mt-1">Start a research chat to see your activity</p>
              </div>
            ) : (
              <ul className="space-y-3">
                {recentActivity.map((activity) => (
                  <li key={activity.id} className="p-3 bg-slate-900/50 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`px-2 py-0.5 text-xs font-medium rounded ${
                        activity.role === 'user' 
                          ? 'bg-indigo-500/20 text-indigo-400' 
                          : 'bg-emerald-500/20 text-emerald-400'
                      }`}>
                        {activity.role === 'user' ? 'Question' : 'Answer'}
                      </span>
                      <span className="text-xs text-slate-600">•</span>
                      <span className="text-xs text-slate-500 truncate">{activity.sessionName}</span>
                    </div>
                    <p className="text-xs text-slate-400 line-clamp-2">{activity.content}</p>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-gradient-to-br from-indigo-900/40 to-purple-900/40 border border-indigo-700/40 rounded-xl p-6">
          <h2 className="text-lg font-semibold text-white mb-3">Quick Start</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="bg-slate-900/50 rounded-lg p-4">
              <Upload size={20} className="text-indigo-400 mb-2" />
              <h3 className="text-sm font-medium text-white mb-1">Upload Papers</h3>
              <p className="text-xs text-slate-400">Add PDF, DOCX, or TXT files to your research library</p>
            </div>
            <div className="bg-slate-900/50 rounded-lg p-4">
              <MessageSquare size={20} className="text-indigo-400 mb-2" />
              <h3 className="text-sm font-medium text-white mb-1">Start Research Chat</h3>
              <p className="text-xs text-slate-400">Ask questions and get insights from your papers</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
