import React, { useEffect, useState } from 'react';
import { Bot, Cpu, Eye, RotateCcw } from 'lucide-react';
import { apiRequest } from '../api/client';
import { ModalDialog, SectionHeader, StatusBadge } from '../components/ui';
import type { AgentTask } from '../types';

interface AgentCatalog {
  agents: Array<{
    agent_name: string;
    role_code: string;
    display_name: string;
    description: string;
  }>;
  ai_providers: Array<{
    provider: string;
    model: string;
    configured: boolean;
    is_simulated: boolean;
    note: string;
  }>;
}

export function AgentActivityPage() {
  const [catalog, setCatalog] = useState<AgentCatalog | null>(null);
  const [tasks, setTasks] = useState<AgentTask[]>([]);
  const [inspectTask, setInspectTask] = useState<AgentTask | null>(null);
  const [filterAgent, setFilterAgent] = useState('');

  const load = async (agentFilter = filterAgent) => {
    const [cat, list] = await Promise.all([
      apiRequest<AgentCatalog>('/agents/catalog'),
      apiRequest<AgentTask[]>(`/agents/tasks${agentFilter ? `?agent_name=${agentFilter}` : ''}`),
    ]);
    setCatalog(cat);
    setTasks(list);
  };

  useEffect(() => {
    void load(filterAgent);
  }, [filterAgent]);

  const handleRetry = async (taskId: number) => {
    await apiRequest(`/agents/tasks/${taskId}/retry`, { method: 'POST' });
    await load(filterAgent);
  };

  return (
    <div>
      <SectionHeader
        title="Autonomous Agent Activity"
        subtitle="Inspect all 8 specialised marketing agents (A–H), AI provider adapters, execution logs, retries, and structured outputs."
      />

      {catalog && (
        <>
          <div className="mb-6 rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
            <h2 className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
              <Cpu className="h-4 w-4 text-indigo-600" />
              Provider-Independent AI Infrastructure
            </h2>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              {catalog.ai_providers.map((p) => (
                <div key={p.provider} className="rounded-lg border border-slate-200 p-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold capitalize text-slate-900">{p.provider}</span>
                    <StatusBadge status={p.configured ? 'connected' : 'unconfigured'} />
                  </div>
                  <p className="mt-1 font-mono text-[11px] text-slate-600">{p.model}</p>
                  <p className="mt-1 text-[11px] text-slate-500">{p.note}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="mb-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {catalog.agents.map((ag) => (
              <button
                key={ag.agent_name}
                type="button"
                onClick={() => setFilterAgent((prev) => (prev === ag.agent_name ? '' : ag.agent_name))}
                className={`rounded-xl border p-4 text-left transition ${
                  filterAgent === ag.agent_name
                    ? 'border-indigo-500 bg-indigo-50/60'
                    : 'border-slate-200 bg-white hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="rounded bg-indigo-100 px-2 py-0.5 text-[10px] font-bold text-indigo-700">
                    {ag.role_code}
                  </span>
                  <Bot className="h-4 w-4 text-slate-400" />
                </div>
                <h3 className="mt-2 text-sm font-bold text-slate-900">{ag.display_name}</h3>
                <p className="mt-1 line-clamp-2 text-xs text-slate-500">{ag.description}</p>
              </button>
            ))}
          </div>
        </>
      )}

      <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-xs">
        <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3">
          <h2 className="text-sm font-semibold text-slate-900">
            Persistent Task Execution History ({tasks.length})
          </h2>
          {filterAgent && (
            <button
              type="button"
              onClick={() => setFilterAgent('')}
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              Clear filter ({filterAgent.replace(/_/g, ' ')})
            </button>
          )}
        </div>
        {tasks.length === 0 ? (
          <p className="p-8 text-center text-xs text-slate-500">
            No agent tasks recorded yet for this filter.
          </p>
        ) : (
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">Agent</th>
                <th className="px-4 py-3">Task</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Provider / Retries</th>
                <th className="px-4 py-3">Summary</th>
                <th className="px-4 py-3 text-right">Inspect</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {tasks.map((t) => (
                <tr key={t.id} className="hover:bg-slate-50/70">
                  <td className="px-4 py-3 font-semibold capitalize text-slate-900">
                    {t.agent_name.replace(/_/g, ' ')}
                  </td>
                  <td className="px-4 py-3 font-mono text-[11px] text-slate-600">{t.task_type}</td>
                  <td className="px-4 py-3"><StatusBadge status={t.status} /></td>
                  <td className="px-4 py-3 text-slate-600">
                    {t.provider_used} · {t.retries}/{t.max_retries}
                  </td>
                  <td className="max-w-md truncate px-4 py-3 text-slate-600">
                    {t.structured_summary || t.error_message || '—'}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="inline-flex items-center gap-1.5">
                      {t.status === 'failed' && (
                        <button
                          type="button"
                          onClick={() => handleRetry(t.id)}
                          className="inline-flex items-center gap-1 rounded border border-amber-300 bg-amber-50 px-2 py-1 text-[11px] font-semibold text-amber-800"
                        >
                          <RotateCcw className="h-3 w-3" /> Retry
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() => setInspectTask(t)}
                        className="inline-flex items-center gap-1 rounded border border-slate-300 px-2 py-1 text-[11px] font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        <Eye className="h-3 w-3" /> JSON
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <ModalDialog
        open={Boolean(inspectTask)}
        title={`Agent Task #${inspectTask?.id ?? ''} — ${inspectTask?.agent_name ?? ''}`}
        onClose={() => setInspectTask(null)}
        maxWidthClass="max-w-2xl"
      >
        {inspectTask && (
          <div className="space-y-4 text-xs">
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge status={inspectTask.status} />
              <span className="rounded bg-slate-100 px-2 py-0.5 font-mono">{inspectTask.provider_used} / {inspectTask.model_used}</span>
            </div>
            <div>
              <h3 className="mb-1 font-semibold text-slate-800">Input Payload</h3>
              <pre className="max-h-40 overflow-auto rounded-lg bg-slate-900 p-3 text-[11px] text-slate-100">
                {JSON.stringify(inspectTask.input_payload_json, null, 2)}
              </pre>
            </div>
            <div>
              <h3 className="mb-1 font-semibold text-slate-800">Structured Output</h3>
              <pre className="max-h-64 overflow-auto rounded-lg bg-slate-900 p-3 text-[11px] text-emerald-200">
                {JSON.stringify(inspectTask.output_payload_json, null, 2)}
              </pre>
            </div>
          </div>
        )}
      </ModalDialog>
    </div>
  );
}
