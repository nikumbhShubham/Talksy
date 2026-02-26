import { CheckCircle2, Clock } from 'lucide-react'

const activities = [
  {
    id: 1,
    user: 'Sarah Johnson',
    campaign: 'Spring Promo',
    phone: '+1 (555) 123-4567',
    status: 'booked',
    time: '2 min ago',
  },
  {
    id: 2,
    user: 'Michael Chen',
    campaign: 'Follow up Q1',
    phone: '+1 (555) 234-5678',
    status: 'pending',
    time: '12 min ago',
  },
  {
    id: 3,
    user: 'Emily Davis',
    campaign: 'Spring Promo',
    phone: '+1 (555) 345-6789',
    status: 'booked',
    time: '34 min ago',
  },
]

export default function RecentActivityCard() {
  return (
    <div className="bg-card border border-border rounded-xl p-6">
      <h3 className="text-lg font-semibold text-foreground mb-6">Recent Call Activity</h3>
      <p className="text-sm text-muted-foreground mb-4">Latest calls from your active campaigns</p>

      <div className="space-y-4">
        {activities.map((activity) => (
          <div
            key={activity.id}
            className="flex items-center justify-between p-3 rounded-lg bg-background border border-border hover:border-primary hover:shadow-sm transition-all"
          >
            <div className="flex items-center gap-3 flex-1">
              <div className="w-10 h-10 rounded-full bg-primary bg-opacity-10 flex items-center justify-center">
                {activity.status === 'booked' ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                ) : (
                  <Clock className="w-5 h-5 text-amber-600" />
                )}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-foreground">{activity.user}</p>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-muted-foreground">{activity.campaign}</span>
                  <span className="text-xs text-muted-foreground">•</span>
                  <span className="text-xs text-muted-foreground">{activity.phone}</span>
                </div>
              </div>
            </div>
            <div className="flex items-center gap-3 ml-4">
              <span
                className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium ${
                  activity.status === 'booked'
                    ? 'bg-emerald-100 text-emerald-700'
                    : 'bg-amber-100 text-amber-700'
                }`}
              >
                {activity.status === 'booked' ? 'Booked' : 'Pending'}
              </span>
              <span className="text-xs text-muted-foreground whitespace-nowrap">{activity.time}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
