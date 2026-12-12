import { Construction } from 'lucide-react'

export default function EmptyState({ icon: Icon, title, description }) {
  return (
    <div className="flex-1 flex items-center justify-center p-6">
      <div className="text-center max-w-md">
        <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-slate-800/50 border border-slate-700/60 mb-6">
          {Icon ? <Icon size={40} className="text-slate-500" /> : <Construction size={40} className="text-slate-500" />}
        </div>
        <h2 className="text-2xl font-bold text-white mb-3">{title || 'Coming Soon'}</h2>
        <p className="text-slate-400 mb-6">
          {description || 'This feature is under development and will be available in a future update.'}
        </p>
        <div className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600/20 border border-indigo-500/30 rounded-lg">
          <Construction size={16} className="text-indigo-400" />
          <span className="text-sm font-medium text-indigo-300">In Development</span>
        </div>
      </div>
    </div>
  )
}
