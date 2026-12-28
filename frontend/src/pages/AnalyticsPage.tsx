import React, { useEffect, useState } from 'react';
import { BarChart3, Download, DollarSign, Sparkles, TrendingUp, Users } from 'lucide-react';
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, SectionHeader, StatCard } from '../components/ui';
import type { AnalyticsOverview } from '../types';

interface OptimizationRecommendation {
  priority: string;
  category: string;
  title: string;
  rationale: string;
  expected_impact: string;
  requires_approval: boolean;
}

export function AnalyticsPage() {
  const [model, setModel] = useState<'last_touch' | 'first_touch' | 'linear'>('last_touch');
  const [includeDemo, setIncludeDemo] = useState(true);
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [optimizations, setOptimizations] = useState<OptimizationRecommendation[]>([]);
  const [report, setReport] = useState<Record<string, unknown> | null>(null);
  const [busyOpt, setBusyOpt] = useState(false);
  const [busyReport, setBusyReport] = useState(false);

  const load = async (m = model, demo = includeDemo) => {
    const res = await apiRequest<AnalyticsOverview>(
      `/analytics/overview?attribution_model=${m}&include_demo=${demo}`,
    );
    setData(res);
  };

  useEffect(() => {
    void load(model, includeDemo);
  }, [model, includeDemo]);

  const handleRunOptimizations = async () => {
    setBusyOpt(true);
    try {
      const res = await apiRequest<{ recommendations: OptimizationRecommendation[] }>(
        `/analytics/optimize?attribution_model=${model}&include_demo=${includeDemo}`,
        { method: 'POST' },
      );
      setOptimizations(res.recommendations);
    } finally {
      setBusyOpt(false);
    }
  };

  const handleGenerateReport = async () => {
    setBusyReport(true);
    try {
      const res = await apiRequest<Record<string, unknown>>(
        `/analytics/report?attribution_model=${model}&include_demo=${includeDemo}`,
        { method: 'POST' },
      );
      setReport(res);
    } finally {
      setBusyReport(false);
    }
  };

  const handleDownloadReport = () => {
    if (!report) return;
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `openmarketing-report-${model}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!data) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading analytics engine...</div>;
  }

  return (
    <div>
      <SectionHeader
        title="Analytics, Attribution & AI Optimisation (Agents G & H)"
        subtitle="Track ROAS, CPA, conversion rate, lead quality, and multi-touch attribution with transparent data labeling."
        actions={
          <>
            <select
              aria-label="Attribution model"
              value={model}
              onChange={(e) => setModel(e.target.value as 'last_touch' | 'first_touch' | 'linear')}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700"
            >
              <option value="last_touch">Last-Touch Attribution</option>
              <option value="first_touch">First-Touch Attribution</option>
              <option value="linear">Linear Multi-Touch</option>
            </select>
            <label className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700">
              <input
                type="checkbox"
                checked={includeDemo}
                onChange={(e) => setIncludeDemo(e.target.checked)}
                className="accent-indigo-600"
              />
              Include Demo Data
            </label>
            <button
              type="button"
              disabled={busyOpt}
              onClick={handleRunOptimizations}
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <Sparkles className="h-3.5 w-3.5" /> {busyOpt ? 'Analysing...' : 'Run Agent H Optimiser'}
            </button>
            <button
              type="button"
              disabled={busyReport}
              onClick={handleGenerateReport}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <BarChart3 className="h-3.5 w-3.5" /> {busyReport ? 'Building...' : 'Executive Report'}
            </button>
          </>
        }
      />

      <div className="mb-5 flex flex-wrap items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-xs text-slate-600">
        {data.kpis.includes_demo_data && <DemoBadge label="Contains Demonstration Data" />}
        <span>{data.data_notice}</span>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Blended ROAS"
          value={`${data.kpis.roas.toFixed(2)}x`}
          subtext={`$${data.kpis.total_revenue.toLocaleString()} rev / $${data.kpis.total_spend.toLocaleString()} spend`}
          icon={<TrendingUp className="h-5 w-5" />}
          highlight="emerald"
        />
        <StatCard
          label="Cost Per Acquisition"
          value={`$${data.kpis.cpa.toFixed(2)}`}
          subtext={`${data.kpis.total_conversions} conversions · CVR ${data.kpis.conversion_rate}%`}
          icon={<DollarSign className="h-5 w-5" />}
          highlight="indigo"
        />
        <StatCard
          label="Click-Through Rate"
          value={`${data.kpis.ctr}%`}
          subtext={`${data.kpis.total_clicks.toLocaleString()} clicks / ${data.kpis.total_impressions.toLocaleString()} impr`}
          icon={<BarChart3 className="h-5 w-5" />}
          highlight="indigo"
        />
        <StatCard
          label="Lead Quality Score"
          value={`${data.kpis.avg_lead_score}/100`}
          subtext={`Hot: ${data.kpis.lead_tiers.hot} · Warm: ${data.kpis.lead_tiers.warm} · Cold: ${data.kpis.lead_tiers.cold}`}
          icon={<Users className="h-5 w-5" />}
          highlight="amber"
        />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-2">
          <h2 className="mb-3 text-sm font-semibold text-slate-900">Daily Revenue vs. Spend Trajectory</h2>
          {data.timeline.length === 0 ? (
            <EmptyState
              icon={<BarChart3 className="h-6 w-6" />}
              title="No time-series analytics yet"
              description="Sync an integration adapter or load the labeled demo dataset from Overview/Settings to visualize daily trends."
            />
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.timeline}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Area type="monotone" dataKey="revenue" name="Revenue ($)" stroke="#4f46e5" fill="#e0e7ff" />
                  <Area type="monotone" dataKey="spend" name="Spend ($)" stroke="#64748b" fill="#f1f5f9" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="mb-3 text-sm font-semibold text-slate-900">Agent H Recommendations</h2>
          {optimizations.length === 0 ? (
            <p className="rounded-lg border border-dashed border-slate-200 p-5 text-center text-xs text-slate-500">
              Click <strong>Run Agent H Optimiser</strong> above to analyse recorded channel ROAS, CTR, and lead quality and generate actionable improvements.
            </p>
          ) : (
            <ul className="space-y-3">
              {optimizations.map((rec, idx) => (
                <li key={idx} className="rounded-lg border border-slate-200 p-3 text-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-slate-900">{rec.title}</span>
                    <span className="rounded bg-indigo-50 px-2 py-0.5 text-[10px] font-bold uppercase text-indigo-700">
                      {rec.priority}
                    </span>
                  </div>
                  <p className="mt-1 text-slate-600">{rec.rationale}</p>
                  <p className="mt-1 font-medium text-emerald-700">Expected: {rec.expected_impact}</p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {data.channels.length > 0 && (
        <div className="mt-6 overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-xs">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">Channel</th>
                <th className="px-4 py-3">Impressions</th>
                <th className="px-4 py-3">Clicks / CTR</th>
                <th className="px-4 py-3">Conversions</th>
                <th className="px-4 py-3">Spend</th>
                <th className="px-4 py-3">Revenue</th>
                <th className="px-4 py-3">CPA / ROAS</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data.channels.map((ch) => (
                <tr key={ch.channel}>
                  <td className="px-4 py-3 font-semibold text-slate-900">
                    <div className="flex items-center gap-2">
                      {ch.channel}
                      {ch.includes_demo && <DemoBadge label="Demo" />}
                    </div>
                  </td>
                  <td className="px-4 py-3">{ch.impressions.toLocaleString()}</td>
                  <td className="px-4 py-3">{ch.clicks.toLocaleString()} ({ch.ctr}%)</td>
                  <td className="px-4 py-3">{ch.conversions}</td>
                  <td className="px-4 py-3">${ch.spend.toLocaleString()}</td>
                  <td className="px-4 py-3 font-semibold text-emerald-700">${ch.revenue.toLocaleString()}</td>
                  <td className="px-4 py-3">${ch.cpa.toFixed(2)} · <strong>{ch.roas.toFixed(2)}x</strong></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {report && (
        <div className="mt-6 rounded-xl border border-indigo-200 bg-white p-5 shadow-xs">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-bold text-slate-900">Automated Executive Performance Report (Agent G + H)</h2>
            <button
              type="button"
              onClick={handleDownloadReport}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" /> Export JSON
            </button>
          </div>
          <p className="text-sm text-slate-700">
            {String((report.analytics_evaluation as Record<string, unknown>)?.executive_summary ?? '')}
          </p>
        </div>
      )}
    </div>
  );
}
