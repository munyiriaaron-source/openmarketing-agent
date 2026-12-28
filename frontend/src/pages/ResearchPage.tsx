import React, { useEffect, useState } from 'react';
import { BookOpen, Search, Shield } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, SectionHeader } from '../components/ui';
import type { ResearchReport } from '../types';

export function ResearchPage() {
  const [reports, setReports] = useState<ResearchReport[]>([]);
  const [active, setActive] = useState<ResearchReport | null>(null);
  const [researchType, setResearchType] = useState<'market' | 'competitor' | 'audience' | 'keywords'>('market');
  const [query, setQuery] = useState('');
  const [industry, setIndustry] = useState('B2B SaaS');
  const [region, setRegion] = useState('Global');
  const [externalNotes, setExternalNotes] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void apiRequest<ResearchReport[]>('/research').then((data) => {
      setReports(data);
      if (data.length > 0) setActive(data[0]);
    });
  }, []);

  const handleRun = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const created = await apiRequest<ResearchReport>('/research/generate', {
        method: 'POST',
        body: JSON.stringify({
          research_type: researchType,
          query,
          industry,
          region,
          external_notes: externalNotes,
        }),
      });
      setReports((prev) => [created, ...prev]);
      setActive(created);
      setQuery('');
      setExternalNotes('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Research request failed.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <SectionHeader
        title="Research Centre (Agent B)"
        subtitle="Conduct market, competitor, audience segmentation, and keyword research from permitted sources."
      />

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-5">
          <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Search className="h-4 w-4 text-indigo-600" />
            New Research Brief
          </h2>
          {error && (
            <div role="alert" className="mb-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
              {error}
            </div>
          )}
          <form onSubmit={handleRun} method="post" className="space-y-3.5">
            <fieldset>
              <legend className="mb-1.5 text-xs font-medium text-slate-700">Research Focus</legend>
              <div className="grid grid-cols-2 gap-2">
                {(['market', 'competitor', 'audience', 'keywords'] as const).map((type) => (
                  <label
                    key={type}
                    className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 text-xs font-medium capitalize ${
                      researchType === type
                        ? 'border-indigo-600 bg-indigo-50 text-indigo-700'
                        : 'border-slate-200 text-slate-700'
                    }`}
                  >
                    <input
                      type="radio"
                      name="research_type"
                      value={type}
                      checked={researchType === type}
                      onChange={() => setResearchType(type)}
                      className="accent-indigo-600"
                    />
                    {type}
                  </label>
                ))}
              </div>
            </fieldset>

            <div>
              <label htmlFor="res-query" className="mb-1 block text-xs font-medium text-slate-700">
                Research Question / Topic *
              </label>
              <input
                id="res-query"
                name="query"
                required
                minLength={3}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. AI attribution platforms for e-commerce"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="res-industry" className="mb-1 block text-xs font-medium text-slate-700">
                  Industry
                </label>
                <input
                  id="res-industry"
                  name="industry"
                  value={industry}
                  onChange={(e) => setIndustry(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label htmlFor="res-region" className="mb-1 block text-xs font-medium text-slate-700">
                  Region
                </label>
                <input
                  id="res-region"
                  name="region"
                  value={region}
                  onChange={(e) => setRegion(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
            </div>

            <div>
              <label htmlFor="res-notes" className="mb-1 flex items-center justify-between text-xs font-medium text-slate-700">
                <span>External Document / Web Notes (Optional)</span>
                <span className="inline-flex items-center gap-1 text-[11px] text-emerald-700">
                  <Shield className="h-3 w-3" /> Prompt-injection sanitized
                </span>
              </label>
              <textarea
                id="res-notes"
                name="external_notes"
                rows={3}
                value={externalNotes}
                onChange={(e) => setExternalNotes(e.target.value)}
                placeholder="Paste permitted competitor copy or customer interview excerpts..."
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>

            <button
              type="submit"
              disabled={busy}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
            >
              {busy ? 'Agent B is researching...' : 'Run Research Analyst'}
            </button>
          </form>

          {reports.length > 0 && (
            <div className="mt-5 border-t border-slate-200 pt-4">
              <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Reports Archive ({reports.length})
              </h3>
              <ul className="space-y-2">
                {reports.map((r) => (
                  <li key={r.id}>
                    <button
                      type="button"
                      onClick={() => setActive(r)}
                      className={`w-full rounded-lg border p-3 text-left ${
                        active?.id === r.id ? 'border-indigo-500 bg-indigo-50/50' : 'border-slate-200 hover:bg-slate-50'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-slate-900">{r.query}</span>
                        {r.is_demo && <DemoBadge />}
                      </div>
                      <span className="mt-1 inline-block rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-600">
                        {r.research_type}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="lg:col-span-7">
          {!active ? (
            <EmptyState
              icon={<BookOpen className="h-6 w-6" />}
              title="No research reports yet"
              description="Launch a market, competitor, audience, or keyword analysis on the left. Agent B sanitizes external notes against prompt injection and structures buyer segments and keyword clusters."
            />
          ) : (
            <div className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="flex items-start justify-between gap-2 border-b border-slate-200 pb-4">
                <div>
                  <span className="rounded bg-indigo-50 px-2 py-0.5 text-[11px] font-semibold uppercase text-indigo-700">
                    {active.research_type} research
                  </span>
                  <h2 className="mt-1 text-lg font-bold text-slate-900">{active.query}</h2>
                  <p className="mt-1 text-sm text-slate-600">{active.summary}</p>
                </div>
                {active.is_demo && <DemoBadge />}
              </div>

              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Key Findings</h3>
                <div className="space-y-2.5">
                  {active.findings_json.map((f, idx) => (
                    <div key={idx} className="rounded-lg border border-slate-200 p-3.5">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-slate-900">{String(f.title ?? '')}</span>
                        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-semibold uppercase text-slate-600">
                          {String(f.impact ?? 'info')} impact
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-600">{String(f.detail ?? '')}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Audience Segments</h3>
                  <div className="space-y-2">
                    {active.segments_json.map((seg, idx) => (
                      <div key={idx} className="rounded-lg border border-slate-200 p-3 text-xs">
                        <p className="font-semibold text-slate-900">{String(seg.name ?? '')}</p>
                        <p className="mt-0.5 text-slate-600">{String(seg.pain_point ?? '')}</p>
                      </div>
                    ))}
                  </div>
                </div>
                <div>
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Keyword Opportunities</h3>
                  <div className="space-y-2">
                    {active.keywords_json.map((kw, idx) => (
                      <div key={idx} className="flex items-center justify-between rounded-lg border border-slate-200 px-3 py-2 text-xs">
                        <span className="font-medium text-slate-900">{String(kw.keyword ?? '')}</span>
                        <span className="rounded bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700">
                          {String(kw.intent ?? '')}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="rounded-lg bg-slate-50 p-3 text-xs text-slate-600">
                <span className="font-semibold text-slate-800">Sources & Governance: </span>
                {active.sources_json.join(' · ')}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
