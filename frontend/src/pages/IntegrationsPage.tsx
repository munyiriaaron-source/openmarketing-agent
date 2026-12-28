import React, { useEffect, useState } from 'react';
import { CheckCircle2, Plug, RefreshCw, Settings2, ShieldCheck } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DemoBadge, ModalDialog, SectionHeader, StatusBadge } from '../components/ui';
import type { IntegrationItem } from '../types';

export function IntegrationsPage() {
  const [items, setItems] = useState<IntegrationItem[]>([]);
  const [selected, setSelected] = useState<IntegrationItem | null>(null);
  const [mode, setMode] = useState<'simulated' | 'live'>('simulated');
  const [credInputs, setCredInputs] = useState<Record<string, string>>({});
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const list = await apiRequest<IntegrationItem[]>('/integrations');
    setItems(list);
  };

  useEffect(() => {
    void load();
  }, []);

  const openConfig = (item: IntegrationItem) => {
    setSelected(item);
    setMode(item.mode);
    const initial: Record<string, string> = {};
    item.required_fields.forEach((f) => {
      initial[f] = '';
    });
    setCredInputs(initial);
    setError(null);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected) return;
    setError(null);
    setNotice(null);
    try {
      const updated = await apiRequest<IntegrationItem>(`/integrations/${selected.provider}`, {
        method: 'PUT',
        body: JSON.stringify({
          mode,
          credentials: credInputs,
        }),
      });
      setItems((prev) => prev.map((i) => (i.provider === updated.provider ? updated : i)));
      setSelected(null);
      setNotice(
        updated.status === 'connected'
          ? `${updated.display_name} updated (${updated.mode} mode).`
          : `${updated.display_name} saved in ${updated.mode} mode — status: ${updated.status}.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Configuration update failed.');
    }
  };

  const handleTest = async (provider: string) => {
    setNotice(null);
    setError(null);
    const res = await apiRequest<{ ok: boolean; message: string }>(`/integrations/${provider}/test`, {
      method: 'POST',
    });
    if (res.ok) setNotice(res.message);
    else setError(res.message);
    await load();
  };

  const handleSync = async (provider: string) => {
    setNotice(null);
    setError(null);
    try {
      const res = await apiRequest<{ mode: string; metrics: { channel: string; revenue: number } }>(
        `/integrations/${provider}/sync`,
        { method: 'POST' },
      );
      setNotice(
        `Synced ${res.metrics.channel} snapshot (${res.mode} mode · $${res.metrics.revenue.toLocaleString()} attributed revenue).`,
      );
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Sync failed.');
      await load();
    }
  };

  return (
    <div>
      <SectionHeader
        title="Third-Party Integrations"
        subtitle="Modular official API adapters with Fernet-encrypted token storage and a transparent Simulated Mode for free local testing."
      />

      <div className="mb-5 flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-3 text-xs text-slate-600">
        <ShieldCheck className="h-4 w-4 shrink-0 text-emerald-600" />
        <span>
          <strong>Honest Integration Guarantee:</strong> Adapters default to <em>Simulated Mode</em> so you can test every workflow safely without API keys. Switching to <em>Live Mode</em> without official credentials clearly reports <strong>Unconfigured</strong> and never fakes external calls.
        </span>
      </div>

      {notice && (
        <div role="status" className="mb-4 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs font-medium text-emerald-800">
          {notice}
        </div>
      )}
      {error && (
        <div role="alert" className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-800">
          {error}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {items.map((item) => (
          <div key={item.provider} className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div>
              <div className="flex items-start justify-between gap-2">
                <div className="rounded-lg bg-slate-100 p-2 text-slate-700">
                  <Plug className="h-4 w-4" />
                </div>
                <div className="flex items-center gap-1.5">
                  {item.mode === 'simulated' && <DemoBadge label="Simulated" />}
                  <StatusBadge status={item.status} />
                </div>
              </div>
              <h2 className="mt-3 text-sm font-bold text-slate-900">{item.display_name}</h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Category: <span className="capitalize">{item.category}</span> · Auth: {item.auth_method}
              </p>

              {item.last_error && (
                <p className="mt-2.5 rounded-lg border border-amber-200 bg-amber-50 p-2 text-[11px] text-amber-900">
                  {item.last_error}
                </p>
              )}

              {Object.keys(item.masked_credentials).length > 0 && (
                <div className="mt-2.5 rounded-lg bg-slate-50 p-2 text-[11px] text-slate-600">
                  <span className="font-semibold">Encrypted Credentials Stored:</span>{' '}
                  {Object.entries(item.masked_credentials)
                    .map(([k, v]) => `${k}=${v}`)
                    .join(', ')}
                </div>
              )}
            </div>

            <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3">
              <button
                type="button"
                onClick={() => openConfig(item)}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                <Settings2 className="h-3.5 w-3.5" /> Configure
              </button>
              <button
                type="button"
                onClick={() => handleTest(item.provider)}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                <CheckCircle2 className="h-3.5 w-3.5" /> Test
              </button>
              <button
                type="button"
                onClick={() => handleSync(item.provider)}
                className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-2.5 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                <RefreshCw className="h-3.5 w-3.5" /> Sync
              </button>
            </div>
          </div>
        ))}
      </div>

      <ModalDialog
        open={Boolean(selected)}
        title={`Configure ${selected?.display_name ?? ''}`}
        onClose={() => setSelected(null)}
      >
        {selected && (
          <form onSubmit={handleSave} method="post" className="space-y-4">
            <fieldset>
              <legend className="mb-1.5 text-xs font-semibold text-slate-700">Operating Mode</legend>
              <div className="grid grid-cols-2 gap-2">
                {(['simulated', 'live'] as const).map((m) => (
                  <label
                    key={m}
                    className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2.5 text-xs font-semibold capitalize ${
                      mode === m ? 'border-indigo-600 bg-indigo-50 text-indigo-700' : 'border-slate-200 text-slate-700'
                    }`}
                  >
                    <input
                      type="radio"
                      name="integration_mode"
                      value={m}
                      checked={mode === m}
                      onChange={() => setMode(m)}
                      className="accent-indigo-600"
                    />
                    {m === 'simulated' ? 'Simulated Sandbox (Free)' : 'Live Official API'}
                  </label>
                ))}
              </div>
            </fieldset>

            <div className="space-y-3">
              <p className="text-xs text-slate-500">
                Required credentials for Live Mode ({selected.auth_method}). Stored encrypted at rest using Fernet symmetric encryption and never returned raw.
              </p>
              {selected.required_fields.map((field) => (
                <div key={field}>
                  <label htmlFor={`cred-${field}`} className="mb-1 block text-xs font-medium text-slate-700">
                    {field}
                  </label>
                  <input
                    id={`cred-${field}`}
                    type="password"
                    autoComplete="off"
                    value={credInputs[field] ?? ''}
                    onChange={(e) => setCredInputs((prev) => ({ ...prev, [field]: e.target.value }))}
                    placeholder={
                      selected.masked_credentials[field]
                        ? `Stored (${selected.masked_credentials[field]}) — leave blank to keep`
                        : `Enter ${field}`
                    }
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              ))}
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setSelected(null)}
                className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Save Integration Settings
              </button>
            </div>
          </form>
        )}
      </ModalDialog>
    </div>
  );
}
