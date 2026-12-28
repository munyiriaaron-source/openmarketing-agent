import React, { useEffect, useState } from 'react';
import { Mail, Plus, RefreshCw, Sparkles, Users } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, ModalDialog, SectionHeader, StatusBadge } from '../components/ui';
import type { EmailSequence, Lead } from '../types';

export function LeadsPage() {
  const [tab, setTab] = useState<'leads' | 'email'>('leads');
  const [leads, setLeads] = useState<Lead[]>([]);
  const [sequences, setSequences] = useState<EmailSequence[]>([]);
  const [leadModalOpen, setLeadModalOpen] = useState(false);
  const [seqModalOpen, setSeqModalOpen] = useState(false);
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [company, setCompany] = useState('');
  const [source, setSource] = useState('website_form');
  const [notes, setNotes] = useState('');
  const [consent, setConsent] = useState(true);
  const [seqName, setSeqName] = useState('');
  const [seqSegment, setSeqSegment] = useState('Hot & Warm Qualified Leads');
  const [seqGoal, setSeqGoal] = useState('Convert qualified prospects into booked product demos');
  const [seqRecipients, setSeqRecipients] = useState('120');
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const [l, s] = await Promise.all([
      apiRequest<Lead[]>('/leads'),
      apiRequest<EmailSequence[]>('/email-sequences'),
    ]);
    setLeads(l);
    setSequences(s);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleAddLead = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const created = await apiRequest<Lead>('/leads', {
        method: 'POST',
        body: JSON.stringify({
          full_name: fullName,
          email,
          company,
          source,
          notes,
          consent_verified: consent,
          auto_qualify: true,
        }),
      });
      setLeads((prev) => [created, ...prev]);
      setLeadModalOpen(false);
      setFullName('');
      setEmail('');
      setCompany('');
      setNotes('');
      setNotice(`Lead captured and scored by Agent F (${created.score}/100 · ${created.qualification_tier.toUpperCase()}).`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to capture lead.');
    }
  };

  const handleRequalify = async (leadId: number) => {
    const updated = await apiRequest<Lead>(`/leads/${leadId}/qualify`, { method: 'POST' });
    setLeads((prev) => prev.map((l) => (l.id === leadId ? updated : l)));
    setNotice(`Agent F refreshed qualification for ${updated.full_name}: ${updated.score}/100.`);
  };

  const handleCreateSequence = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const created = await apiRequest<EmailSequence>('/email-sequences', {
        method: 'POST',
        body: JSON.stringify({
          name: seqName,
          audience_segment: seqSegment,
          goal: seqGoal,
          recipient_count: Number(seqRecipients) || 50,
        }),
      });
      setSequences((prev) => [created, ...prev]);
      setSeqModalOpen(false);
      setSeqName('');
      setNotice(
        created.status === 'pending_approval'
          ? `Email sequence '${created.name}' created and routed to Approval Queue (bulk communication policy).`
          : `Email sequence '${created.name}' activated.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create email sequence.');
    }
  };

  return (
    <div>
      <SectionHeader
        title="Lead Management & Email Automation (Agent F)"
        subtitle="Capture authorized leads with consent tracking, score qualification with Agent F, and automate approval-gated email sequences."
        actions={
          <>
            <button
              type="button"
              onClick={() => {
                setError(null);
                setSeqModalOpen(true);
              }}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <Mail className="h-3.5 w-3.5" /> New Email Sequence
            </button>
            <button
              type="button"
              onClick={() => {
                setError(null);
                setLeadModalOpen(true);
              }}
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <Plus className="h-4 w-4" /> Capture Lead
            </button>
          </>
        }
      />

      <div className="mb-5 flex gap-2 border-b border-slate-200 pb-3">
        <button
          type="button"
          onClick={() => setTab('leads')}
          className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold ${
            tab === 'leads' ? 'bg-indigo-600 text-white' : 'bg-white text-slate-600 hover:bg-slate-100'
          }`}
        >
          Leads Pipeline ({leads.length})
        </button>
        <button
          type="button"
          onClick={() => setTab('email')}
          className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold ${
            tab === 'email' ? 'bg-indigo-600 text-white' : 'bg-white text-slate-600 hover:bg-slate-100'
          }`}
        >
          Email Automation Sequences ({sequences.length})
        </button>
      </div>

      {notice && (
        <div role="status" className="mb-4 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-xs font-medium text-indigo-800">
          {notice}
        </div>
      )}

      {tab === 'leads' ? (
        leads.length === 0 ? (
          <EmptyState
            icon={<Users className="h-6 w-6" />}
            title="No leads captured yet"
            description="Add an authorized lead or load the labeled demo dataset to inspect Agent F qualification scoring and tier routing."
            action={
              <button
                type="button"
                onClick={() => setLeadModalOpen(true)}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Capture First Lead
              </button>
            }
          />
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-xs">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3">Lead</th>
                  <th className="px-4 py-3">Source</th>
                  <th className="px-4 py-3">Qualification Score</th>
                  <th className="px-4 py-3">Tier / Status</th>
                  <th className="px-4 py-3">Consent</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {leads.map((lead) => (
                  <tr key={lead.id} className="hover:bg-slate-50/70">
                    <td className="px-4 py-3.5">
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-slate-900">{lead.full_name}</span>
                        {lead.is_demo && <DemoBadge />}
                      </div>
                      <p className="text-slate-500">{lead.email} {lead.company ? `· ${lead.company}` : ''}</p>
                      {lead.notes && <p className="mt-0.5 line-clamp-1 text-[11px] text-slate-500">{lead.notes}</p>}
                    </td>
                    <td className="px-4 py-3.5 capitalize text-slate-700">{lead.source.replace(/_/g, ' ')}</td>
                    <td className="px-4 py-3.5">
                      <div className="flex items-center gap-2">
                        <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-200">
                          <div
                            className={`h-full rounded-full ${
                              lead.score >= 75 ? 'bg-emerald-500' : lead.score >= 50 ? 'bg-amber-500' : 'bg-slate-400'
                            }`}
                            style={{ width: `${lead.score}%` }}
                          />
                        </div>
                        <span className="font-semibold text-slate-900">{lead.score}/100</span>
                      </div>
                    </td>
                    <td className="px-4 py-3.5">
                      <div className="flex flex-wrap gap-1.5">
                        <StatusBadge status={lead.qualification_tier} />
                        <StatusBadge status={lead.status} />
                      </div>
                    </td>
                    <td className="px-4 py-3.5">
                      <span className={lead.consent_verified ? 'font-medium text-emerald-700' : 'font-medium text-rose-700'}>
                        {lead.consent_verified ? 'Verified' : 'Unverified'}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-right">
                      <button
                        type="button"
                        onClick={() => handleRequalify(lead.id)}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1 text-[11px] font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        <RefreshCw className="h-3 w-3" /> Score
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      ) : sequences.length === 0 ? (
        <EmptyState
          icon={<Mail className="h-6 w-6" />}
          title="No email sequences yet"
          description="Create an AI-drafted nurture sequence. Bulk email activation requires explicit human approval by default."
          action={
            <button
              type="button"
              onClick={() => setSeqModalOpen(true)}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Build Email Sequence
            </button>
          }
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {sequences.map((seq) => (
            <div key={seq.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <StatusBadge status={seq.status} />
                    {seq.is_demo && <DemoBadge />}
                  </div>
                  <h3 className="mt-2 text-sm font-bold text-slate-900">{seq.name}</h3>
                  <p className="text-xs text-slate-500">
                    Segment: {seq.audience_segment} · Recipients: {seq.recipient_count}
                  </p>
                </div>
                <div className="text-right text-xs text-slate-600">
                  <p className="font-semibold text-slate-900">Sent: {seq.sent_count}</p>
                  <p>Open: {seq.open_rate}% · Click: {seq.click_rate}%</p>
                </div>
              </div>
              <ol className="mt-3 space-y-1.5 border-t border-slate-100 pt-3">
                {seq.steps_json.map((step, idx) => (
                  <li key={idx} className="rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-700">
                    <span className="font-semibold text-indigo-700">
                      Day {String(step.delay_days ?? step.day ?? idx)}:
                    </span>{' '}
                    {String(step.subject ?? '')}
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </div>
      )}

      <ModalDialog open={leadModalOpen} title="Capture Authorized Lead" onClose={() => setLeadModalOpen(false)}>
        {error && (
          <div role="alert" className="mb-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
            {error}
          </div>
        )}
        <form onSubmit={handleAddLead} method="post" className="space-y-3">
          <div>
            <label htmlFor="lead-name" className="mb-1 block text-xs font-medium text-slate-700">
              Full Name *
            </label>
            <input
              id="lead-name"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="lead-email" className="mb-1 block text-xs font-medium text-slate-700">
                Work Email *
              </label>
              <input
                id="lead-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="lead-company" className="mb-1 block text-xs font-medium text-slate-700">
                Company
              </label>
              <input
                id="lead-company"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label htmlFor="lead-source" className="mb-1 block text-xs font-medium text-slate-700">
              Authorized Source
            </label>
            <select
              id="lead-source"
              value={source}
              onChange={(e) => setSource(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="website_form">Website Form</option>
              <option value="demo_request">Demo Request</option>
              <option value="google_ads">Google Ads Lead Form</option>
              <option value="meta_ads">Meta Lead Form</option>
              <option value="linkedin_organic">LinkedIn Organic</option>
              <option value="partner_referral">Partner Referral</option>
            </select>
          </div>
          <div>
            <label htmlFor="lead-notes" className="mb-1 block text-xs font-medium text-slate-700">
              Intent / Discovery Notes
            </label>
            <textarea
              id="lead-notes"
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="e.g. Interested in enterprise agency pricing for 12 clients"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <label className="flex items-center gap-2 text-xs text-slate-700">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
              className="accent-indigo-600"
            />
            Verified opt-in consent from authorized source (required before automated outreach)
          </label>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setLeadModalOpen(false)}
              className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <Sparkles className="h-3.5 w-3.5" /> Save & Qualify with Agent F
            </button>
          </div>
        </form>
      </ModalDialog>

      <ModalDialog open={seqModalOpen} title="Create Email Automation Sequence" onClose={() => setSeqModalOpen(false)}>
        <form onSubmit={handleCreateSequence} method="post" className="space-y-3">
          <div>
            <label htmlFor="seq-name" className="mb-1 block text-xs font-medium text-slate-700">
              Sequence Name *
            </label>
            <input
              id="seq-name"
              required
              minLength={2}
              value={seqName}
              onChange={(e) => setSeqName(e.target.value)}
              placeholder="e.g. Q1 Qualified Demo Follow-up"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="seq-seg" className="mb-1 block text-xs font-medium text-slate-700">
                Audience Segment
              </label>
              <input
                id="seq-seg"
                required
                value={seqSegment}
                onChange={(e) => setSeqSegment(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="seq-rcpt" className="mb-1 block text-xs font-medium text-slate-700">
                Estimated Recipients
              </label>
              <input
                id="seq-rcpt"
                type="number"
                min={1}
                value={seqRecipients}
                onChange={(e) => setSeqRecipients(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label htmlFor="seq-goal" className="mb-1 block text-xs font-medium text-slate-700">
              Sequence Goal
            </label>
            <input
              id="seq-goal"
              value={seqGoal}
              onChange={(e) => setSeqGoal(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setSeqModalOpen(false)}
              className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Draft & Request Bulk Approval
            </button>
          </div>
        </form>
      </ModalDialog>
    </div>
  );
}
