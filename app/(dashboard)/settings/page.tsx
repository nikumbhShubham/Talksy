'use client'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Bell, Lock, Users, Palette, Save } from 'lucide-react'

export default function SettingsPage() {
  const sections = [
    { id: 'account', label: 'Account Settings', icon: Lock },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'team', label: 'Team Members', icon: Users },
    { id: 'appearance', label: 'Appearance', icon: Palette },
  ]

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Settings</h1>
        <p className="text-muted-foreground mt-1">Manage your account and preferences</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Navigation */}
        <div className="lg:col-span-1">
          <div className="space-y-1 sticky top-8">
            {sections.map((section) => {
              const Icon = section.icon
              return (
                <button
                  key={section.id}
                  className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
                >
                  <Icon className="w-4 h-4" />
                  <span className="text-sm font-medium">{section.label}</span>
                </button>
              )
            })}
          </div>
        </div>

        {/* Content */}
        <div className="lg:col-span-3 space-y-6">
          {/* Account Settings */}
          <div className="bg-card border border-border rounded-xl p-6 space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-1">Account Settings</h2>
              <p className="text-sm text-muted-foreground">Update your account information</p>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-foreground mb-2">First Name</label>
                  <Input type="text" defaultValue="John" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-foreground mb-2">Last Name</label>
                  <Input type="text" defaultValue="Doe" />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Email</label>
                <Input type="email" defaultValue="john@company.com" />
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Company</label>
                <Input type="text" defaultValue="Acme Corporation" />
              </div>

              <div className="pt-4 border-t border-border">
                <h3 className="text-sm font-semibold text-foreground mb-4">Security</h3>
                <Button variant="outline">Change Password</Button>
              </div>
            </div>

            <Button className="gap-2">
              <Save className="w-4 h-4" />
              Save Changes
            </Button>
          </div>

          {/* Notifications */}
          <div className="bg-card border border-border rounded-xl p-6 space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-1">Notifications</h2>
              <p className="text-sm text-muted-foreground">Manage how you receive updates</p>
            </div>

            <div className="space-y-4">
              {[
                { label: 'Campaign Updates', description: 'Get notified when campaigns complete', enabled: true },
                { label: 'Performance Alerts', description: 'Alerts when performance drops', enabled: true },
                { label: 'System Status', description: 'Notifications about system uptime', enabled: false },
                { label: 'Weekly Reports', description: 'Receive weekly performance summaries', enabled: true },
              ].map((notif, i) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-lg bg-background border border-border">
                  <div>
                    <p className="text-sm font-medium text-foreground">{notif.label}</p>
                    <p className="text-xs text-muted-foreground">{notif.description}</p>
                  </div>
                  <input
                    type="checkbox"
                    defaultChecked={notif.enabled}
                    className="w-5 h-5 rounded border-border accent-primary cursor-pointer"
                  />
                </div>
              ))}
            </div>

            <Button className="gap-2">
              <Save className="w-4 h-4" />
              Save Preferences
            </Button>
          </div>

          {/* Team Members */}
          <div className="bg-card border border-border rounded-xl p-6 space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-1">Team Members</h2>
              <p className="text-sm text-muted-foreground">Manage your team and their access levels</p>
            </div>

            <div className="space-y-3">
              {[
                { name: 'Sarah Manager', email: 'sarah@company.com', role: 'Admin' },
                { name: 'Mike Agent', email: 'mike@company.com', role: 'Agent' },
                { name: 'Lisa Analytics', email: 'lisa@company.com', role: 'Analyst' },
              ].map((member, i) => (
                <div key={i} className="flex items-center justify-between p-4 rounded-lg bg-background border border-border">
                  <div>
                    <p className="text-sm font-medium text-foreground">{member.name}</p>
                    <p className="text-xs text-muted-foreground">{member.email}</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-primary/10 text-primary">
                      {member.role}
                    </span>
                    <button className="text-muted-foreground hover:text-foreground text-sm">Edit</button>
                  </div>
                </div>
              ))}
            </div>

            <Button className="gap-2">
              <Users className="w-4 h-4" />
              Invite Team Member
            </Button>
          </div>

          {/* Appearance */}
          <div className="bg-card border border-border rounded-xl p-6 space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-1">Appearance</h2>
              <p className="text-sm text-muted-foreground">Customize your interface preferences</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-3">Theme</label>
              <div className="space-y-2">
                {['Light', 'Dark', 'System'].map((theme) => (
                  <label key={theme} className="flex items-center gap-3 p-3 rounded-lg cursor-pointer hover:bg-background border border-border">
                    <input
                      type="radio"
                      name="theme"
                      defaultChecked={theme === 'Light'}
                      className="w-4 h-4 accent-primary cursor-pointer"
                    />
                    <span className="text-sm font-medium text-foreground">{theme}</span>
                  </label>
                ))}
              </div>
            </div>

            <Button className="gap-2">
              <Save className="w-4 h-4" />
              Save Appearance
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
