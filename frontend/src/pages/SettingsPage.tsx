import React, { useEffect, useState } from 'react';
import { AlertOctagon, History, Save, Shield, Users } from 'lucide-react';
import { apiRequest } from '../api/client';
import { SectionHeader, StatusBadge } from '../components/ui';
import type { AuditLog, User, WorkspaceSettings } from '../types';

export function SettingsPage({
  currentUser,
  onSettingsChanged,
}: {
  currentUser: User;
  onSettingsChanged: () => void;
}) {
  const [settings, setSettings] = useState<WorkspaceSettings | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [estopReason, setEstopReason] = useState('Manual operator halt');
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const [ws, logs] = await Promise.all([
      apiRequest<WorkspaceSettings>('/settings'),
      apiRequest<AuditLog[]>('/audit-logs?limit=40'),
    ]);
    setSettings(ws);
    setAuditLogs(logs);
    if (currentUser.role === 'admin') {
      const u = await apiRequest<User[]>('/auth/users');
      setUsers(u);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settings) return;
    setError(null);
    setNotice(null);
    try {
      const updated = await apiRequest<WorkspaceSettings>('/settings', {
        method: 'PUT',
        body: JSON.stringify({
          org_name: settings.org_name,
          daily_spend_limit: Number(settings.daily_spend_limit),
          monthly_spend_limit: Number(settings.monthly_spend_limit),
          require_approval_for_spend: settings.require_approval_for_spend,
          require_approval_for_budget_change: settings.require_approval_for_budget_change,
          require_approval_for_publishing: settings.require_approval_for_publishing,
          require_approval_for_bulk_comms: settings.require_approval_for_bulk_comms,
          default_ai_provider: settings.default_ai_provider,
        }),
      });
      setSettings(updated);
      setNotice('Governance policies and spending limits saved.');
      onSettingsChanged();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Only administrators can update workspace policies.');
    }
  };

  const handleEmergencyStop = async (active: boolean) => {
    setError(null);
    setNotice(null);
    try {
      const updated = await apiRequest<WorkspaceSettings>('/settings/emergency-stop', {
        method: 'POST',
        body: JSON.stringify({ active, reason: estopReason }),
      });
      setSettings(updated);
      setNotice(
        active
          ? 'EMERGENCY STOP ACTIVATED: All autonomous agents, workflows, and external publishing are now halted.'
          : 'Emergency Stop released. Autonomous operations may resume under approval policies.',
      );
      onSettingsChanged();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Emergency stop update failed.');
    }
  };

  const handleRoleChange = async (userId: number, role: User['role']) => {
    await apiRequest(`/auth/users/${userId}`, {
      method: 'PATCH',
      body: JSON.stringify({ role }),
    });
    setNotice('User role updated and logged.');
    await load();
  };

  if (!settings) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading governance settings...</div>;
  }

  return (
    <div>
      <SectionHeader
        title="Settings, Governance & Security Audit"
        subtitle="Configure approval policies, spending caps, emergency stop kill-switch, RBAC permissions, and immutable audit logs."
      />

      {notice && (
        <div role="status" className="mb-4 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-xs font-medium text-indigo-800">
          {notice}
        </div>
      )}
      {error && (
        <div role="alert" className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-800">
          {error}
        </div>
      )}

      {/* Emergency Stop Kill Switch */}
      <div
        className={`mb-6 rounded-xl border p-5 ${
          settings.emergency_stop_active
            ? 'border-rose-300 bg-rose-50'
            : 'border-slate-200 bg-white'
        }`}
      >
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div className="flex items-start gap-3">
            <AlertOctagon className={`mt-0.5 h-6 w-6 shrink-0 ${settings.emergency_stop_active ? 'text-rose-600' : 'text-slate-400'}`} />
            <div>
              <h2 className="text-sm font-bold text-slate-900">
                Emergency Stop Kill-Switch {settings.emergency_stop_active ? '(ACTIVE)' : '(Standby)'}
              </h2>
              <p className="mt-0.5 text-xs text-slate-600">
                Immediately halts all running workflows, blocks autonomous agents, and suspends external publishing and spend execution.
              </p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {!settings.emergency_stop_active && (
              <input
                aria-label="Emergency stop reason"
                value={estopReason}
                onChange={(e) => setEstopReason(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                placeholder="Reason for halt"
              />
            )}
            <button
              type="button"
              onClick={() => handleEmergencyStop(!settings.emergency_stop_active)}
              className={`rounded-lg px-4 py-2 text-xs font-bold text-white shadow-xs ${
                settings.emergency_stop_active
                  ? 'bg-emerald-600 hover:bg-emerald-700'
                  : 'bg-rose-600 hover:bg-rose-700'
              }`}
            >
              {settings.emergency_stop_active ? 'Release Emergency Stop' : 'Trigger Emergency Stop'}
            </button>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <form onSubmit={handleSave} method="post" className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-6">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Shield className="h-4 w-4 text-indigo-600" />
            Spending Limits & Approval Policies
          </h2>
          <div>
            <label htmlFor="ws-org" className="mb-1 block text-xs font-medium text-slate-700">
              Workspace Organization Name
            </label>
            <input
              id="ws-org"
              value={settings.org_name}
              onChange={(e) => setSettings({ ...settings, org_name: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="ws-daily" className="mb-1 block text-xs font-medium text-slate-700">
                Daily Spend Limit ($)
              </label>
              <input
                id="ws-daily"
                type="number"
                min={0}
                value={settings.daily_spend_limit}
                onChange={(e) => setSettings({ ...settings, daily_spend_limit: Number(e.target.value) })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="ws-monthly" className="mb-1 block text-xs font-medium text-slate-700">
                Monthly Spend Limit ($)
              </label>
              <input
                id="ws-monthly"
                type="number"
                min={0}
                value={settings.monthly_spend_limit}
                onChange={(e) => setSettings({ ...settings, monthly_spend_limit: Number(e.target.value) })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label htmlFor="ws-ai" className="mb-1 block text-xs font-medium text-slate-700">
              Default AI Provider
            </label>
            <select
              id="ws-ai"
              value={settings.default_ai_provider}
              onChange={(e) => setSettings({ ...settings, default_ai_provider: e.target.value })}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="auto">Auto (Configured Live Key → Local → Simulated)</option>
              <option value="simulated">Simulated Offline AI Engine (Free)</option>
              <option value="anthropic">Anthropic Claude (requires ANTHROPIC_API_KEY)</option>
              <option value="openai">OpenAI-Compatible (requires OPENAI_API_KEY)</option>
              <option value="local">Local LLM (Ollama / LM Studio)</option>
            </select>
          </div>

          <fieldset className="space-y-2 border-t border-slate-100 pt-3">
            <legend className="text-xs font-semibold text-slate-700">Mandatory Explicit Approval Gates</legend>
            {[
              ['require_approval_for_spend', 'Require explicit approval for advertising expenditure'],
              ['require_approval_for_budget_change', 'Require explicit approval for budget modifications'],
              ['require_approval_for_publishing', 'Require explicit approval for external social publishing'],
              ['require_approval_for_bulk_comms', 'Require explicit approval for bulk email sequences'],
            ].map(([key, label]) => (
              <label key={key} className="flex items-center gap-2 text-xs text-slate-700">
                <input
                  type="checkbox"
                  checked={Boolean(settings[key as keyof WorkspaceSettings])}
                  onChange={(e) => setSettings({ ...settings, [key]: e.target.checked })}
                  className="accent-indigo-600"
                />
                {label}
              </label>
            ))}
          </fieldset>

          <button
            type="submit"
            disabled={currentUser.role !== 'admin'}
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            <Save className="h-3.5 w-3.5" /> Save Governance Policies
          </button>
          {currentUser.role !== 'admin' && (
            <p className="text-[11px] text-slate-500">Only workspace administrators can modify global policies.</p>
          )}
        </form>

        <div className="space-y-6 lg:col-span-6">
          {currentUser.role === 'admin' && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-900">
                <Users className="h-4 w-4 text-indigo-600" />
                Role-Based Access Control (RBAC)
              </h2>
              <ul className="divide-y divide-slate-100 text-xs">
                {users.map((u) => (
                  <li key={u.id} className="flex items-center justify-between gap-2 py-2.5">
                    <div>
                      <p className="font-semibold text-slate-900">{u.full_name}</p>
                      <p className="text-slate-500">{u.email}</p>
                    </div>
                    <select
                      aria-label={`Role for ${u.email}`}
                      value={u.role}
                      disabled={u.id === currentUser.id}
                      onChange={(e) => handleRoleChange(u.id, e.target.value as User['role'])}
                      className="rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold capitalize"
                    >
                      <option value="admin">admin</option>
                      <option value="manager">manager</option>
                      <option value="analyst">analyst</option>
                      <option value="viewer">viewer</option>
                    </select>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-900">
              <History className="h-4 w-4 text-indigo-600" />
              Immutable Audit Log ({auditLogs.length})
            </h2>
            <ul className="max-h-72 space-y-2 overflow-y-auto pr-1 text-xs">
              {auditLogs.map((log) => (
                <li key={log.id} className="rounded-lg border border-slate-100 bg-slate-50 p-2.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[11px] font-semibold text-slate-800">{log.action}</span>
                    <StatusBadge status={log.status} />
                  </div>
                  <p className="mt-1 text-[11px] text-slate-500">
                    Actor: {log.actor_email} ({log.actor_type}) · Resource: {log.resource_type}
                    {log.resource_id ? ` #${log.resource_id}` : ''}
                  </p>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
