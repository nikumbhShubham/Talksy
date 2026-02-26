export default function MonthlyGoalCard() {
  return (
    <div className="bg-card border border-border rounded-xl p-6">
      <h3 className="text-lg font-semibold text-foreground mb-6">Monthly Goal</h3>
      
      <p className="text-sm text-muted-foreground mb-4">December 2024</p>

      {/* Bookings Progress */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-foreground">Bookings</span>
          <span className="text-sm font-semibold text-foreground">248 / 300</span>
        </div>
        <div className="h-2 bg-muted rounded-full overflow-hidden">
          <div
            className="h-full bg-primary transition-all"
            style={{ width: '82%' }}
          ></div>
        </div>
        <p className="text-xs text-muted-foreground mt-1">82% of monthly target</p>
      </div>

      {/* Call Volume Progress */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-foreground">Call Volume</span>
          <span className="text-sm font-semibold text-foreground">1,244 / 1,500</span>
        </div>
        <div className="h-2 bg-muted rounded-full overflow-hidden">
          <div
            className="h-full bg-accent transition-all"
            style={{ width: '83%' }}
          ></div>
        </div>
        <p className="text-xs text-muted-foreground mt-1">83% of monthly target</p>
      </div>

      {/* Time Remaining */}
      <div className="pt-4 border-t border-border space-y-3">
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Days remaining</span>
          <span className="font-semibold text-foreground">12 days</span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Daily target</span>
          <span className="font-semibold text-foreground">5 bookings</span>
        </div>
      </div>
    </div>
  )
}
