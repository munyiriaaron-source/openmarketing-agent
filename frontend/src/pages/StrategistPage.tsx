import React, { useEffect, useState } from 'react';
import { Compass, Sparkles, Target } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, SectionHeader } from '../components/ui';
import type { MarketingStrategy } from '../types';

export function StrategistPage() {
  const [strategies, setStrategies] = useState<MarketingStrategy[]>([]);
  const [selected, setSelected] = useState<MarketingStrategy | null>(null);
  const [businessName, setBusinessName] = useState('');
  const [objective, setObjective] = useState('');
  const [targetMarket, setTargetMarket] = useState('');
  const [monthlyBudget, setMonthlyBudget] = useState('3000');
  const [competitors, setCompetitors] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const list = await apiRequest<MarketingStrategy[]>('/strategies');
    setStrategies(list);
    if (list.length > 0 && !selected) setSelected(list[0]);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const created = await apiRequest<MarketingStrategy>('/strategies/generate', {
        method: 'POST',
        body: JSON.stringify({
          business_name: businessName,
          objective,
          target_market: targetMarket,
          monthly_budget: Number(monthlyBudget) || 0,
          competitors: competitors
            .split(',')
            .map((c) => c.trim())
            .filter(Boolean),
        }),
      });
      setStrategies((prev) => [created, ...prev]);
      setSelected(created);
      setBusinessName('');
      setObjective('');
      setTargetMarket('');
      setCompetitors('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Strategy generation failed.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <SectionHeader
        title="AI Marketing Strategist (Agent A)"
        subtitle="Analyse business goals, target markets, competitive gaps, channel budget splits, and KPI targets."
      />

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-5">
          <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Sparkles className="h-4 w-4 text-indigo-600" />
            Generate Marketing Strategy
          </h2>
          {error && (
            <div role="alert" className="mb-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
              {error}
            </div>
          )}
          <form onSubmit={handleGenerate} method="post" className="space-y-3.5">
            <div>
              <label htmlFor="strat-biz" className="mb-1 block text-xs font-medium text-slate-700">
                Business / Brand Name *
              </label>
              <input
                id="strat-biz"
                name="business_name"
                required
                minLength={2}
                value={businessName}
                onChange={(e) => setBusinessName(e.target.value)}
                placeholder="e.g. CloudPulse Analytics"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="strat-obj" className="mb-1 block text-xs font-medium text-slate-700">
                Primary Marketing Objective *
              </label>
              <textarea
                id="strat-obj"
                name="objective"
                required
                minLength={5}
                rows={3}
                value={objective}
                onChange={(e) => setObjective(e.target.value)}
                placeholder="e.g. Generate 200 qualified B2B product demos per month at under $90 CPA"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="strat-market" className="mb-1 block text-xs font-medium text-slate-700">
                Target Market & ICP *
              </label>
              <input
                id="strat-market"
                name="target_market"
                required
                minLength={3}
                value={targetMarket}
                onChange={(e) => setTargetMarket(e.target.value)}
                placeholder="e.g. Mid-market SaaS founders & marketing directors"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="strat-budget" className="mb-1 block text-xs font-medium text-slate-700">
                  Monthly Budget ($)
                </label>
                <input
                  id="strat-budget"
                  name="monthly_budget"
                  type="number"
                  min={0}
                  step={100}
                  value={monthlyBudget}
                  onChange={(e) => setMonthlyBudget(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label htmlFor="strat-comp" className="mb-1 block text-xs font-medium text-slate-700">
                  Competitors (comma-separated)
                </label>
                <input
                  id="strat-comp"
                  name="competitors"
                  value={competitors}
                  onChange={(e) => setCompetitors(e.target.value)}
                  placeholder="HubSpot, Marketo"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
            </div>
            <button
              type="submit"
              disabled={busy}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
            >
              {busy ? 'Agent A is analysing...' : 'Run Marketing Strategist'}
            </button>
          </form>

          {strategies.length > 0 && (
            <div className="mt-6 border-t border-slate-200 pt-4">
              <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Saved Blueprints ({strategies.length})
              </h3>
              <ul className="space-y-2">
                {strategies.map((s) => (
                  <li key={s.id}>
                    <button
                      type="button"
                      onClick={() => setSelected(s)}
                      className={`w-full rounded-lg border p-3 text-left transition ${
                        selected?.id === s.id
                          ? 'border-indigo-500 bg-indigo-50/50'
                          : 'border-slate-200 hover:bg-slate-50'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-slate-900">{s.title}</span>
                        {s.is_demo && <DemoBadge />}
                      </div>
                      <p className="mt-0.5 line-clamp-1 text-xs text-slate-500">{s.objective}</p>
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="lg:col-span-7">
          {!selected ? (
            <EmptyState
              icon={<Compass className="h-6 w-6" />}
              title="No marketing strategy selected"
              description="Submit a business objective on the left so Agent A (Marketing Strategist) can produce a channel mix, positioning statement, competitor gap table, and KPI targets."
            />
          ) : (
            <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="flex flex-wrap items-start justify-between gap-2 border-b border-slate-200 pb-4">
                <div>
                  <h2 className="text-lg font-bold text-slate-900">{selected.title}</h2>
                  <p className="mt-1 text-sm text-slate-600">{selected.summary}</p>
                </div>
                {selected.is_demo && <DemoBadge />}
              </div>

              <div className="rounded-lg bg-indigo-50/60 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-indigo-700">Positioning Statement</p>
                <p className="mt-1 text-sm text-slate-800">{selected.positioning}</p>
              </div>

              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Channel Allocation Mix
                </h3>
                <div className="grid gap-3 sm:grid-cols-2">
                  {selected.channels_json.map((ch, idx) => (
                    <div key={idx} className="rounded-lg border border-slate-200 p-3">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-slate-900">{String(ch.channel ?? '')}</span>
                        <span className="rounded bg-indigo-100 px-2 py-0.5 text-xs font-bold text-indigo-700">
                          {String(ch.allocation_pct ?? '')}%
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-600">{String(ch.role ?? '')}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Competitive Opportunity Gaps
                  </h3>
                  <ul className="space-y-2">
                    {selected.competitors_json.map((comp, idx) => (
                      <li key={idx} className="rounded-lg border border-slate-200 p-3 text-xs">
                        <span className="font-semibold text-slate-900">{String(comp.name ?? '')}</span>
                        <p className="mt-0.5 text-slate-600">
                          {String(comp.opportunity_gap ?? comp.gap ?? '')}
                        </p>
                      </li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Target KPIs
                  </h3>
                  <ul className="space-y-2">
                    {selected.kpis_json.map((kpi, idx) => (
                      <li
                        key={idx}
                        className="flex items-center justify-between rounded-lg border border-slate-200 px-3 py-2.5 text-xs"
                      >
                        <span className="flex items-center gap-1.5 font-medium text-slate-700">
                          <Target className="h-3.5 w-3.5 text-emerald-600" />
                          {String(kpi.metric ?? '')}
                        </span>
                        <span className="font-semibold text-slate-900">{String(kpi.target ?? '')}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
