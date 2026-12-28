import React, { useEffect, useState } from 'react';
import {
  AlertOctagon,
  ArrowRight,
  Bot,
  CheckSquare,
  DollarSign,
  FlaskConical,
  Megaphone,
  Sparkles,
  TrendingUp,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, SectionHeader, StatCard, StatusBadge } from '../components/ui';
import type { AgentTask, AnalyticsOverview, NavSection } from '../types';

interface OverviewPayload {
  workspace: {
    org_name: string;
    emergency_stop_active: boolean;
    emergency_stop_reason: string | null;
    daily_spend_limit: number;
    monthly_spend_limit: number;
  };
  counts: {
    strategies: number;
    research_reports: number;
    content_assets: number;
    campaigns: number;
    calendar_items: number;
    leads: number;
    pending_approvals: number;
    active_workflows: number;
  };
  kpis: AnalyticsOverview['kpis'];
  channels: AnalyticsOverview['channels'];
  timeline: AnalyticsOverview['timeline'];
  data_notice: string;
  recent_tasks: AgentTask[];
  integrations_summary: {
    total: number;
    simulated: number;
    live_connected: number;
  };
}

export function OverviewPage({
  onNavigate,
  onWorkspaceRefresh,
}: {
  onNavigate: (section: NavSection) => void;
  onWorkspaceRefresh: () => void;
}) {
  const [data, setData] = useState<OverviewPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyDemo, setBusyDemo] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await apiRequest<OverviewPayload>('/overview');
      setData(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const handleLoadDemo = async () => {
    setBusyDemo(true);
    setMessage(null);
    try {
      const res = await apiRequest<{ message: string }>('/settings/demo-data/load', { method: 'POST' });
      setMessage(res.message);
      await load();
      onWorkspaceRefresh();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Could not load demo dataset.');
    } finally {
      setBusyDemo(false);
    }
  };

  const handleClearDemo = async () => {
    setBusyDemo(true);
    setMessage(null);
    try {
      await apiRequest('/settings/demo-data/clear', { method: 'POST' });
      setMessage('Demonstration records cleared. Only live/recorded workspace records remain.');
      await load();
      onWorkspaceRefresh();
    } finally {
      setBusyDemo(false);
    }
  };

  if (loading || !data) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading workspace telemetry...</div>;
  }

  return (
    <div>
      <SectionHeader
        title="Executive Overview"
        subtitle={`${data.workspace.org_name} · Spend caps: $${data.workspace.daily_spend_limit.toLocaleString()}/day · $${data.workspace.monthly_spend_limit.toLocaleString()}/month`}
        actions={
          <>
            {data.kpis.includes_demo_data ? (
              <button
                type="button"
                disabled={busyDemo}
                onClick={handleClearDemo}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                <FlaskConical className="h-3.5 w-3.5 text-violet-600" />
                Clear Demo Data
              </button>
            ) : (
              <button
                type="button"
                disabled={busyDemo}
                onClick={handleLoadDemo}
                className="inline-flex items-center gap-1.5 rounded-lg border border-violet-200 bg-violet-50 px-3.5 py-2 text-xs font-semibold text-violet-700 hover:bg-violet-100"
              >
                <FlaskConical className="h-3.5 w-3.5" />
                Load Labeled Demo Dataset
              </button>
            )}
            <button
              type="button"
              onClick={() => onNavigate('workflows')}
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700"
            >
              <Sparkles className="h-3.5 w-3.5" />
              Launch Autonomous Loop
            </button>
          </>
        }
      />

      {data.workspace.emergency_stop_active && (
        <div
          role="alert"
          className="mb-5 flex items-center justify-between gap-4 rounded-xl border border-rose-300 bg-rose-50 px-4 py-3 text-sm text-rose-800"
        >
          <div className="flex items-center gap-2.5">
            <AlertOctagon className="h-5 w-5 shrink-0 text-rose-600" />
            <div>
              <span className="font-semibold">Emergency Stop Active:</span>{' '}
              {data.workspace.emergency_stop_reason || 'All autonomous agents and publishing actions are halted.'}
            </div>
          </div>
          <button
            type="button"
            onClick={() => onNavigate('settings')}
            className="rounded-lg bg-rose-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-rose-700"
          >
            Manage in Settings
          </button>
        </div>
      )}

      {data.kpis.includes_demo_data && (
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-violet-200 bg-violet-50/70 px-4 py-3 text-xs text-violet-900">
          <div className="flex items-center gap-2">
            <DemoBadge label="Demonstration Data Included" />
            <span>{data.data_notice}</span>
          </div>
        </div>
      )}

      {message && (
        <div role="status" className="mb-5 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-xs font-medium text-indigo-800">
          {message}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Attributed Revenue"
          value={`$${data.kpis.total_revenue.toLocaleString()}`}
          subtext={`Spend: $${data.kpis.total_spend.toLocaleString()} · ROAS: ${data.kpis.roas.toFixed(2)}x`}
          icon={<DollarSign className="h-5 w-5" />}
          highlight="emerald"
        />
        <StatCard
          label="Pending Approvals"
          value={String(data.counts.pending_approvals)}
          subtext={`${data.counts.active_workflows} active autonomous workflow(s)`}
          icon={<CheckSquare className="h-5 w-5" />}
          highlight={data.counts.pending_approvals > 0 ? 'amber' : 'indigo'}
        />
        <StatCard
          label="Qualified Pipeline"
          value={String(data.counts.leads)}
          subtext={`Avg lead score: ${data.kpis.avg_lead_score}/100 · ${data.kpis.lead_tiers.hot} hot`}
          icon={<Users className="h-5 w-5" />}
          highlight="indigo"
        />
        <StatCard
          label="Active Campaigns"
          value={String(data.kpis.active_campaigns)}
          subtext={`${data.counts.campaigns} total · ${data.integrations_summary.simulated}/${data.integrations_summary.total} adapters simulated`}
          icon={<Megaphone className="h-5 w-5" />}
          highlight="indigo"
        />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Channel Revenue vs. Ad Spend</h2>
              <p className="text-xs text-slate-500">
                {data.kpis.includes_demo_data ? 'Includes labeled demonstration telemetry' : 'Recorded workspace snapshots'}
              </p>
            </div>
            <button
              type="button"
              onClick={() => onNavigate('analytics')}
              className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              Full Analytics <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
          {data.channels.length === 0 ? (
            <EmptyState
              icon={<TrendingUp className="h-6 w-6" />}
              title="No performance snapshots recorded yet"
              description="Sync a simulated integration, launch an autonomous workflow, or load the clearly labeled demo dataset to inspect multi-channel attribution charts."
              action={
                <button
                  type="button"
                  onClick={handleLoadDemo}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Load Labeled Demo Data
                </button>
              }
            />
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.channels}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="channel" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="spend" name="Spend ($)" fill="#94a3b8" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="revenue" name="Revenue ($)" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">Recent Agent Activity</h2>
            <button
              type="button"
              onClick={() => onNavigate('agents')}
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              View all
            </button>
          </div>
          {data.recent_tasks.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-200 p-6 text-center text-xs text-slate-500">
              <Bot className="mx-auto mb-2 h-6 w-6 text-slate-400" />
              No autonomous agent tasks executed yet. Try generating a strategy or launching a workflow.
            </div>
          ) : (
            <ul className="space-y-3">
              {data.recent_tasks.map((task) => (
                <li key={task.id} className="rounded-lg border border-slate-100 bg-slate-50/70 p-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold capitalize text-slate-800">
                      {task.agent_name.replace(/_/g, ' ')}
                    </span>
                    <StatusBadge status={task.status} />
                  </div>
                  <p className="mt-1 line-clamp-2 text-xs text-slate-600">
                    {task.structured_summary || task.error_message || task.task_type}
                  </p>
                  <p className="mt-1 text-[11px] text-slate-400">
                    Provider: {task.provider_used} · Retries: {task.retries}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
