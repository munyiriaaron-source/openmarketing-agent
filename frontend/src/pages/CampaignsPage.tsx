import React, { useEffect, useState } from 'react';
import { DollarSign, Megaphone, Plus, SlidersHorizontal } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, ModalDialog, SectionHeader, StatusBadge } from '../components/ui';
import type { Campaign } from '../types';

export function CampaignsPage() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [createOpen, setCreateOpen] = useState(false);
  const [budgetTarget, setBudgetTarget] = useState<Campaign | null>(null);
  const [name, setName] = useState('');
  const [objective, setObjective] = useState('');
  const [channel, setChannel] = useState('Google Ads');
  const [budgetTotal, setBudgetTotal] = useState('1500');
  const [budgetDaily, setBudgetDaily] = useState('50');
  const [newTotal, setNewTotal] = useState('');
  const [newDaily, setNewDaily] = useState('');
  const [reason, setReason] = useState('');
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const list = await apiRequest<Campaign[]>('/campaigns');
    setCampaigns(list);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    try {
      const created = await apiRequest<Campaign>('/campaigns', {
        method: 'POST',
        body: JSON.stringify({
          name,
          objective,
          channel,
          budget_total: Number(budgetTotal),
          budget_daily: Number(budgetDaily),
          use_ai_plan: true,
        }),
      });
      setCampaigns((prev) => [created, ...prev]);
      setCreateOpen(false);
      setName('');
      setObjective('');
      setNotice(
        created.status === 'pending_approval'
          ? `Campaign '${created.name}' planned by Agent D and queued in Approvals before spending budget.`
          : `Campaign '${created.name}' created and active.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Campaign creation failed.');
    }
  };

  const handleBudgetUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!budgetTarget) return;
    setError(null);
    try {
      const res = await apiRequest<{ message?: string }>(`/campaigns/${budgetTarget.id}/budget`, {
        method: 'PATCH',
        body: JSON.stringify({
          budget_total: Number(newTotal),
          budget_daily: Number(newDaily),
          reason,
        }),
      });
      setBudgetTarget(null);
      setNotice(res.message || 'Budget change processed.');
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Budget change failed.');
    }
  };

  return (
    <div>
      <SectionHeader
        title="Campaign Manager (Agent D)"
        subtitle="Plan multi-channel campaigns with AI ad-set structures, workspace spend caps, and budget-change approval gates."
        actions={
          <button
            type="button"
            onClick={() => {
              setError(null);
              setCreateOpen(true);
            }}
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Plus className="h-4 w-4" /> New AI Campaign Plan
          </button>
        }
      />

      {notice && (
        <div role="status" className="mb-4 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-xs font-medium text-indigo-800">
          {notice}
        </div>
      )}

      {campaigns.length === 0 ? (
        <EmptyState
          icon={<Megaphone className="h-6 w-6" />}
          title="No campaigns planned yet"
          description="Create a campaign to let Agent D design ad sets, targeting, and exclusions while enforcing your daily and monthly spend caps."
          action={
            <button
              type="button"
              onClick={() => setCreateOpen(true)}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Create First Campaign
            </button>
          }
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {campaigns.map((camp) => {
            const pct = camp.budget_total > 0 ? Math.min(100, Math.round((camp.spent_amount / camp.budget_total) * 100)) : 0;
            const adSets = ((camp.structure_json?.ad_sets as Array<Record<string, unknown>>) || []);
            return (
              <div key={camp.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <StatusBadge status={camp.status} />
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                        {camp.channel}
                      </span>
                      {camp.is_demo && <DemoBadge />}
                    </div>
                    <h2 className="mt-2 text-base font-bold text-slate-900">{camp.name}</h2>
                    <p className="mt-1 text-xs text-slate-600">{camp.objective}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setBudgetTarget(camp);
                      setNewTotal(String(camp.budget_total));
                      setNewDaily(String(camp.budget_daily));
                      setReason('');
                      setError(null);
                    }}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  >
                    <SlidersHorizontal className="h-3.5 w-3.5" /> Budget
                  </button>
                </div>

                <div className="mt-4 rounded-lg bg-slate-50 p-3">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-slate-600">
                      Spent: ${camp.spent_amount.toLocaleString()} / ${camp.budget_total.toLocaleString()}
                    </span>
                    <span className="font-semibold text-slate-800">${camp.budget_daily.toLocaleString()}/day</span>
                  </div>
                  <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200">
                    <div className="h-full rounded-full bg-indigo-600" style={{ width: `${pct}%` }} />
                  </div>
                </div>

                {adSets.length > 0 && (
                  <div className="mt-3">
                    <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                      AI-Planned Structure
                    </p>
                    <div className="space-y-1">
                      {adSets.map((as, idx) => (
                        <div key={idx} className="flex items-center justify-between text-xs text-slate-700">
                          <span>{String(as.name ?? '')}</span>
                          <span className="font-medium text-slate-500">{String(as.budget_share_pct ?? '')}% share</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      <ModalDialog open={createOpen} title="Create AI-Planned Campaign" onClose={() => setCreateOpen(false)}>
        {error && (
          <div role="alert" className="mb-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
            {error}
          </div>
        )}
        <form onSubmit={handleCreate} method="post" className="space-y-3.5">
          <div>
            <label htmlFor="camp-name" className="mb-1 block text-xs font-medium text-slate-700">
              Campaign Name *
            </label>
            <input
              id="camp-name"
              required
              minLength={2}
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Q2 High-Intent Search"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label htmlFor="camp-obj" className="mb-1 block text-xs font-medium text-slate-700">
              Campaign Objective *
            </label>
            <textarea
              id="camp-obj"
              required
              minLength={5}
              rows={2}
              value={objective}
              onChange={(e) => setObjective(e.target.value)}
              placeholder="e.g. Acquire 80 qualified demo requests under $75 CPA"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label htmlFor="camp-ch" className="mb-1 block text-xs font-medium text-slate-700">
              Channel
            </label>
            <select
              id="camp-ch"
              value={channel}
              onChange={(e) => setChannel(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="Google Ads">Google Ads</option>
              <option value="Meta Ads">Meta Ads</option>
              <option value="LinkedIn Ads">LinkedIn Ads</option>
              <option value="Multi-Channel">Multi-Channel</option>
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="camp-total" className="mb-1 block text-xs font-medium text-slate-700">
                Total Budget ($)
              </label>
              <input
                id="camp-total"
                type="number"
                min={0}
                value={budgetTotal}
                onChange={(e) => setBudgetTotal(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="camp-daily" className="mb-1 block text-xs font-medium text-slate-700">
                Daily Budget Cap ($)
              </label>
              <input
                id="camp-daily"
                type="number"
                min={0}
                value={budgetDaily}
                onChange={(e) => setBudgetDaily(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <p className="rounded-lg bg-amber-50 p-2.5 text-xs text-amber-800">
            Governance Policy: Campaigns with ad spend are routed to the Approval Queue before activation and checked against workspace spend limits.
          </p>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setCreateOpen(false)}
              className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <DollarSign className="h-3.5 w-3.5" /> Create & Request Approval
            </button>
          </div>
        </form>
      </ModalDialog>

      <ModalDialog
        open={Boolean(budgetTarget)}
        title={`Request Budget Change: ${budgetTarget?.name ?? ''}`}
        onClose={() => setBudgetTarget(null)}
      >
        {error && (
          <div role="alert" className="mb-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
            {error}
          </div>
        )}
        <form onSubmit={handleBudgetUpdate} method="post" className="space-y-3.5">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="upd-total" className="mb-1 block text-xs font-medium text-slate-700">
                New Total Budget ($)
              </label>
              <input
                id="upd-total"
                type="number"
                min={0}
                required
                value={newTotal}
                onChange={(e) => setNewTotal(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="upd-daily" className="mb-1 block text-xs font-medium text-slate-700">
                New Daily Cap ($)
              </label>
              <input
                id="upd-daily"
                type="number"
                min={0}
                required
                value={newDaily}
                onChange={(e) => setNewDaily(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label htmlFor="upd-reason" className="mb-1 block text-xs font-medium text-slate-700">
              Reason for Change
            </label>
            <input
              id="upd-reason"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="e.g. Shifting 15% from lower-ROAS channel"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setBudgetTarget(null)}
              className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Submit Budget Request
            </button>
          </div>
        </form>
      </ModalDialog>
    </div>
  );
}
