import React, { useEffect, useState } from 'react';
import {
  Activity,
  AlertOctagon,
  BarChart3,
  Calendar,
  Compass,
  FileText,
  LayoutDashboard,
  LogOut,
  Megaphone,
  Menu,
  Plug,
  Search,
  Settings,
  Sparkles,
  Users,
  Workflow,
  X,
} from 'lucide-react';
import { apiRequest, getStoredToken, setStoredToken } from './api/client';
import { AgentActivityPage } from './pages/AgentActivityPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { AuthPage } from './pages/AuthPage';
import { CalendarPage } from './pages/CalendarPage';
import { CampaignsPage } from './pages/CampaignsPage';
import { ContentStudioPage } from './pages/ContentStudioPage';
import { IntegrationsPage } from './pages/IntegrationsPage';
import { LeadsPage } from './pages/LeadsPage';
import { OverviewPage } from './pages/OverviewPage';
import { ResearchPage } from './pages/ResearchPage';
import { SettingsPage } from './pages/SettingsPage';
import { StrategistPage } from './pages/StrategistPage';
import { WorkflowsPage } from './pages/WorkflowsPage';
import type { NavSection, User, WorkspaceSettings } from './types';

const NAV_ITEMS: Array<{ id: NavSection; label: string; icon: React.ReactNode; group: string }> = [
  { id: 'overview', label: 'Overview', icon: <LayoutDashboard className="h-4 w-4" />, group: 'Core' },
  { id: 'strategist', label: 'AI Strategist', icon: <Compass className="h-4 w-4" />, group: 'Strategy & Research' },
  { id: 'research', label: 'Research Centre', icon: <Search className="h-4 w-4" />, group: 'Strategy & Research' },
  { id: 'content', label: 'Content Studio', icon: <FileText className="h-4 w-4" />, group: 'Execution' },
  { id: 'campaigns', label: 'Campaign Manager', icon: <Megaphone className="h-4 w-4" />, group: 'Execution' },
  { id: 'calendar', label: 'Social Calendar', icon: <Calendar className="h-4 w-4" />, group: 'Execution' },
  { id: 'leads', label: 'Lead Management', icon: <Users className="h-4 w-4" />, group: 'Execution' },
  { id: 'analytics', label: 'Analytics', icon: <BarChart3 className="h-4 w-4" />, group: 'Intelligence' },
  { id: 'workflows', label: 'Automation Workflows', icon: <Workflow className="h-4 w-4" />, group: 'Intelligence' },
  { id: 'integrations', label: 'Integrations', icon: <Plug className="h-4 w-4" />, group: 'System' },
  { id: 'agents', label: 'Agent Activity', icon: <Activity className="h-4 w-4" />, group: 'System' },
  { id: 'settings', label: 'Settings', icon: <Settings className="h-4 w-4" />, group: 'System' },
];

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [activeNav, setActiveNav] = useState<NavSection>('overview');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [pendingApprovals, setPendingApprovals] = useState(0);
  const [wsSettings, setWsSettings] = useState<WorkspaceSettings | null>(null);

  const refreshShellStatus = async () => {
    try {
      const [approvals, settings] = await Promise.all([
        apiRequest<Array<{ id: number }>>('/approvals?status=pending'),
        apiRequest<WorkspaceSettings>('/settings'),
      ]);
      setPendingApprovals(approvals.length);
      setWsSettings(settings);
    } catch {
      // ignore shell status errors during logout
    }
  };

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setCheckingAuth(false);
      return;
    }
    void apiRequest<User>('/auth/me')
      .then((me) => {
        setUser(me);
        return refreshShellStatus();
      })
      .catch(() => {
        setStoredToken(null);
      })
      .finally(() => setCheckingAuth(false));
  }, []);

  if (checkingAuth) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-500">
        Initializing OpenMarketing Agent...
      </div>
    );
  }

  if (!user) {
    return (
      <AuthPage
        onAuthenticated={(u) => {
          setUser(u);
          void refreshShellStatus();
        }}
      />
    );
  }

  const handleLogout = () => {
    setStoredToken(null);
    setUser(null);
    setActiveNav('overview');
  };

  const renderSection = () => {
    switch (activeNav) {
      case 'overview':
        return <OverviewPage onNavigate={setActiveNav} onWorkspaceRefresh={refreshShellStatus} />;
      case 'strategist':
        return <StrategistPage />;
      case 'research':
        return <ResearchPage />;
      case 'content':
        return <ContentStudioPage />;
      case 'campaigns':
        return <CampaignsPage />;
      case 'calendar':
        return <CalendarPage />;
      case 'leads':
        return <LeadsPage />;
      case 'analytics':
        return <AnalyticsPage />;
      case 'workflows':
        return <WorkflowsPage onApprovalCountChange={refreshShellStatus} />;
      case 'integrations':
        return <IntegrationsPage />;
      case 'agents':
        return <AgentActivityPage />;
      case 'settings':
        return <SettingsPage currentUser={user} onSettingsChanged={refreshShellStatus} />;
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-slate-950 text-slate-200 transition-transform lg:static lg:translate-x-0 ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <p className="text-sm font-bold leading-none text-white">OpenMarketing</p>
              <p className="mt-0.5 text-[11px] text-slate-400">Autonomous Agent OS</p>
            </div>
          </div>
          <button
            type="button"
            aria-label="Close navigation menu"
            onClick={() => setMobileMenuOpen(false)}
            className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav aria-label="Main navigation" className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {NAV_ITEMS.map((item) => {
            const active = activeNav === item.id;
            return (
              <button
                key={item.id}
                type="button"
                aria-current={active ? 'page' : undefined}
                onClick={() => {
                  setActiveNav(item.id);
                  setMobileMenuOpen(false);
                }}
                className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-xs font-medium transition ${
                  active
                    ? 'bg-indigo-600 text-white shadow-xs'
                    : 'text-slate-300 hover:bg-slate-900 hover:text-white'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  {item.icon}
                  {item.label}
                </span>
                {item.id === 'workflows' && pendingApprovals > 0 && (
                  <span className="rounded-full bg-amber-400 px-1.5 py-0.5 text-[10px] font-bold text-slate-950">
                    {pendingApprovals}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="border-t border-slate-800 p-4">
          <div className="flex items-center justify-between gap-2">
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-white">{user.full_name}</p>
              <p className="truncate text-[11px] capitalize text-slate-400">{user.role} · {user.email}</p>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              aria-label="Sign out"
              title="Sign out"
              className="rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-white"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-200 bg-white/95 px-4 py-3 backdrop-blur-xs sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              aria-label="Open navigation menu"
              onClick={() => setMobileMenuOpen(true)}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 lg:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>
            <span className="text-xs font-semibold text-slate-600">
              {wsSettings?.org_name ?? 'OpenMarketing Workspace'}
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            {wsSettings?.emergency_stop_active && (
              <button
                type="button"
                onClick={() => setActiveNav('settings')}
                className="inline-flex items-center gap-1 rounded-full bg-rose-600 px-3 py-1 text-xs font-bold text-white"
              >
                <AlertOctagon className="h-3.5 w-3.5" /> EMERGENCY STOP
              </button>
            )}
            {pendingApprovals > 0 && (
              <button
                type="button"
                onClick={() => setActiveNav('workflows')}
                className="rounded-full border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800 hover:bg-amber-100"
              >
                {pendingApprovals} Pending Approval{pendingApprovals === 1 ? '' : 's'}
              </button>
            )}
            <span className="hidden rounded-full border border-slate-200 bg-slate-100 px-2.5 py-1 text-[11px] font-medium text-slate-600 sm:inline">
              AI: {wsSettings?.default_ai_provider ?? 'auto'}
            </span>
          </div>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6 lg:p-8">{renderSection()}</main>
      </div>
    </div>
  );
}
