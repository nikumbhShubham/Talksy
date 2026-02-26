import { LucideIcon } from 'lucide-react'

interface StatCardProps {
  title: string
  value: string
  change: string
  changeType: 'positive' | 'negative' | 'neutral'
  icon: LucideIcon
  subtext: string
  accentColor?: string
}

export default function StatCard({
  title,
  value,
  change,
  changeType,
  icon: Icon,
  subtext,
  accentColor = 'rgb(79, 172, 254)',
}: StatCardProps) {
  const changeColor =
    changeType === 'positive'
      ? 'text-emerald-600'
      : changeType === 'negative'
        ? 'text-red-600'
        : 'text-slate-500'

  return (
    <div className="bg-card border border-border rounded-xl p-6 hover:border-border hover:shadow-sm transition-all">
      <div className="flex items-start justify-between mb-4">
        <div>
          <p className="text-sm text-muted-foreground font-medium">{title}</p>
          <h3 className="text-2xl font-bold text-foreground mt-1">{value}</h3>
        </div>
        <div
          className="p-3 rounded-lg"
          style={{ backgroundColor: `${accentColor}15` }}
        >
          <Icon
            className="w-5 h-5"
            style={{ color: accentColor }}
          />
        </div>
      </div>
      <div className="flex items-center gap-2">
        <span className={`text-sm font-medium ${changeColor}`}>{change}</span>
        <span className="text-xs text-muted-foreground">{subtext}</span>
      </div>
    </div>
  )
}
