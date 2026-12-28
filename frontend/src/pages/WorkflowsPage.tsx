import React, { useEffect, useState } from 'react';
import { Check, CheckCircle2, Play, ShieldAlert, Square, Workflow, X } from 'lucide-react';
import { apiRequest } from '../api/client';
import { EmptyState, SectionHeader, StatusBadge } from '../components/ui';
import type { ApprovalRequest, WorkflowRun } from '../types';

export function WorkflowsPage({ onApprovalCountChange }: { onApprovalCountChange: () => void }) {
  const [workflows, setWorkflows] = useState<WorkflowRun[]>([]);
  const [approvals, setApprovals] = useState<ApprovalRequest[]>([]);
  const [name, setName] = useState('');
  const [objective, setObjective] = useState('');
  const [businessName, setBusinessName] = useState('OpenMarketing Growth Team');
  const [targetMarket, setTargetMarket] = useState('B2B SaaS marketing teams & agencies');
  const [budget, setBudget] = useState('1200');
  const [channel, setChannel] = useState('Meta Ads');
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const [wfs, apps] = await Promise.all([
      apiRequest<WorkflowRun[]>('/workflows'),
      apiRequest<ApprovalRequest[]>('/approvals'),
    ]);
    setWorkflows(wfs);
    setApprovals(apps);
    onApprovalCountChange();
  };

  useEffect(() => {
    void load();
  }, []);

  const handleLaunch = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      const wf = await apiRequest<WorkflowRun>('/workflows/launch', {
        method: 'POST',
        body: JSON.stringify({
          name,
          objective,
          business_name: businessName,
          target_market: targetMarket,
          proposed_budget: Number(budget) || 0,
          primary_channel: channel,
        }),
      });
      setName('');
      setObjective('');
      setNotice(
        wf.status === 'awaiting_approval'
          ? `Workflow '${wf.name}' completed Steps 1–5 and paused at Step 6 awaiting your explicit approval below.`
          : `Workflow '${wf.name}' completed all 11 steps.`,
      );
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Workflow launch failed.');
    } finally {
      setBusy(false);
    }
  };

  const handleDecision = async (approvalId: number, decision: 'approved' | 'rejected') => {
    setError(null);
    setNotice(null);
    try {
      await apiRequest(`/approvals/${approvalId}/decide`, {
        method: 'POST',
        body: JSON.stringify({
          decision,
          note: decision === 'approved' ? 'Approved via Automation Governance Queue' : 'Rejected by operator',
        }),
      });
      setNotice(
        decision === 'approved'
          ? 'Approved! Permitted actions executed and downstream workflow steps completed.'
          : 'Approval request rejected and logged to Audit Trail.',
      );
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not submit decision.');
    }
  };

  const handleStop = async (wfId: number) => {
    await apiRequest(`/workflows/${wfId}/stop`, { method: 'POST' });
    setNotice('Workflow stopped safely.');
    await load();
  };

  const pendingApprovals = approvals.filter((a) => a.status === 'pending');

  return (
    <div>
      <SectionHeader
        title="Autonomous Workflows & Approval Governance"
        subtitle="Run the 11-step closed-loop marketing engine from objective to report — with mandatory human approval gates."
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

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-5">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-900">
              <Play className="h-4 w-4 text-indigo-600" />
              Launch 11-Step Autonomous Loop
            </h2>
            <form onSubmit={handleLaunch} method="post" className="space-y-3">
              <div>
                <label htmlFor="wf-name" className="mb-1 block text-xs font-medium text-slate-700">
                  Workflow Name *
                </label>
                <input
                  id="wf-name"
                  required
                  minLength={3}
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Q2 Inbound Demand Sprint"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label htmlFor="wf-obj" className="mb-1 block text-xs font-medium text-slate-700">
                  Marketing Objective *
                </label>
                <textarea
                  id="wf-obj"
                  required
                  minLength={10}
                  rows={3}
                  value={objective}
                  onChange={(e) => setObjective(e.target.value)}
                  placeholder="e.g. Acquire 100 qualified agency leads under $75 CPA with LinkedIn + Meta retargeting"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="wf-biz" className="mb-1 block text-xs font-medium text-slate-700">
                    Business Name
                  </label>
                  <input
                    id="wf-biz"
                    value={businessName}
                    onChange={(e) => setBusinessName(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label htmlFor="wf-budget" className="mb-1 block text-xs font-medium text-slate-700">
                    Proposed Budget ($)
                  </label>
                  <input
                    id="wf-budget"
                    type="number"
                    min={0}
                    value={budget}
                    onChange={(e) => setBudget(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="wf-market" className="mb-1 block text-xs font-medium text-slate-700">
                    Target Market
                  </label>
                  <input
                    id="wf-market"
                    value={targetMarket}
                    onChange={(e) => setTargetMarket(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label htmlFor="wf-channel" className="mb-1 block text-xs font-medium text-slate-700">
                    Primary Channel
                  </label>
                  <select
                    id="wf-channel"
                    value={channel}
                    onChange={(e) => setChannel(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  >
                    <option value="Meta Ads">Meta Ads</option>
                    <option value="Google Ads">Google Ads</option>
                  </select>
                </div>
              </div>
              <button
                type="submit"
                disabled={busy}
                className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
              >
                {busy ? 'Agents A–E planning...' : 'Start Autonomous Workflow'}
              </button>
            </form>
          </div>

          <div className="rounded-xl border border-amber-200 bg-white p-5 shadow-xs">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
                <ShieldAlert className="h-4 w-4 text-amber-600" />
                Pending Approval Queue ({pendingApprovals.length})
              </h2>
            </div>
            {pendingApprovals.length === 0 ? (
              <p className="rounded-lg bg-slate-50 p-4 text-center text-xs text-slate-500">
                No pending approvals. Advertising spend, budget changes, external publishing, and bulk emails appear here before execution.
              </p>
            ) : (
              <div className="space-y-3">
                {pendingApprovals.map((req) => (
                  <div key={req.id} className="rounded-lg border border-amber-200 bg-amber-50/40 p-3.5 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold text-slate-900">{req.title}</span>
                      <span className="rounded bg-amber-100 px-2 py-0.5 text-[10px] font-bold uppercase text-amber-800">
                        {req.action_type.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <p className="mt-1 text-slate-600">{req.description}</p>
                    <div className="mt-3 flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => handleDecision(req.id, 'approved')}
                        className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
                      >
                        <Check className="h-3.5 w-3.5" /> Approve & Execute
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDecision(req.id, 'rejected')}
                        className="inline-flex items-center gap-1 rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-50"
                      >
                        <X className="h-3.5 w-3.5" /> Reject
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="space-y-4 lg:col-span-7">
          {workflows.length === 0 ? (
            <EmptyState
              icon={<Workflow className="h-6 w-6" />}
              title="No autonomous workflows executed yet"
              description="Submit a marketing objective on the left. Agents B, A, C, D, and E will automatically research, strategize, draft assets, plan the campaign, and pause at Step 6 for your approval before executing Steps 7–11."
            />
          ) : (
            workflows.map((wf) => (
              <div key={wf.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                <div className="flex flex-wrap items-start justify-between gap-2 border-b border-slate-100 pb-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <StatusBadge status={wf.status} />
                      <span className="text-xs font-medium text-slate-500">Step {wf.current_step} / 11</span>
                    </div>
                    <h3 className="mt-1.5 text-base font-bold text-slate-900">{wf.name}</h3>
                    <p className="mt-0.5 text-xs text-slate-600">{wf.objective}</p>
                  </div>
                  {(wf.status === 'running' || wf.status === 'awaiting_approval') && (
                    <button
                      type="button"
                      onClick={() => handleStop(wf.id)}
                      className="inline-flex items-center gap-1 rounded-lg border border-rose-200 bg-rose-50 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-100"
                    >
                      <Square className="h-3 w-3" /> Stop
                    </button>
                  )}
                </div>

                <ol className="mt-3 grid gap-1.5 sm:grid-cols-2">
                  {wf.steps_json.map((step) => (
                    <li
                      key={step.step}
                      className={`flex items-start gap-2 rounded-lg border p-2.5 text-xs ${
                        step.status === 'completed'
                          ? 'border-emerald-200 bg-emerald-50/40'
                          : step.status === 'awaiting_approval'
                            ? 'border-amber-300 bg-amber-50'
                            : 'border-slate-100 bg-slate-50/60'
                      }`}
                    >
                      <CheckCircle2
                        className={`mt-0.5 h-3.5 w-3.5 shrink-0 ${
                          step.status === 'completed'
                            ? 'text-emerald-600'
                            : step.status === 'awaiting_approval'
                              ? 'text-amber-600'
                              : 'text-slate-300'
                        }`}
                      />
                      <div>
                        <p className="font-semibold text-slate-800">
                          {step.step}. {step.name}
                        </p>
                        {step.detail && <p className="mt-0.5 text-[11px] text-slate-600">{step.detail}</p>}
                      </div>
                    </li>
                  ))}
                </ol>

                {wf.result_summary && (
                  <p className="mt-3 rounded-lg bg-slate-50 p-3 text-xs text-slate-700">
                    <strong>Outcome:</strong> {wf.result_summary}
                  </p>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
