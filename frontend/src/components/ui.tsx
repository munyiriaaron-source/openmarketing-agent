import React, { useEffect, useId, useRef } from 'react';
import { AlertTriangle, CheckCircle2, Clock, FlaskConical, Info, PauseCircle, X, XCircle } from 'lucide-react';

export function StatusBadge({ status }: { status: string }) {
  const normalized = (status || 'unknown').toLowerCase();
  const config: Record<string, { cls: string; icon: React.ReactNode; label: string }> = {
    active: { cls: 'bg-emerald-50 text-emerald-700 border-emerald-200', icon: <CheckCircle2 className="h-3.5 w-3.5" />, label: 'Active' },
    connected: { cls: 'bg-emerald-50 text-emerald-700 border-emerald-200', icon: <CheckCircle2 className="h-3.5 w-3.5" />, label: 'Connected' },
    completed: { cls: 'bg-emerald-50 text-emerald-700 border-emerald-200', icon: <CheckCircle2 className="h-3.5 w-3.5" />, label: 'Completed' },
    approved: { cls: 'bg-emerald-50 text-emerald-700 border-emerald-200', icon: <CheckCircle2 className="h-3.5 w-3.5" />, label: 'Approved' },
    published: { cls: 'bg-indigo-50 text-indigo-700 border-indigo-200', icon: <CheckCircle2 className="h-3.5 w-3.5" />, label: 'Published' },
    qualified: { cls: 'bg-emerald-50 text-emerald-700 border-emerald-200', icon: <CheckCircle2 className="h-3.5 w-3.5" />, label: 'Qualified' },
    hot: { cls: 'bg-rose-50 text-rose-700 border-rose-200', icon: <AlertTriangle className="h-3.5 w-3.5" />, label: 'Hot Lead' },
    warm: { cls: 'bg-amber-50 text-amber-800 border-amber-200', icon: <Clock className="h-3.5 w-3.5" />, label: 'Warm Lead' },
    cold: { cls: 'bg-slate-100 text-slate-700 border-slate-200', icon: <Info className="h-3.5 w-3.5" />, label: 'Cold Lead' },
    pending: { cls: 'bg-amber-50 text-amber-800 border-amber-200', icon: <Clock className="h-3.5 w-3.5" />, label: 'Pending' },
    pending_approval: { cls: 'bg-amber-50 text-amber-800 border-amber-200', icon: <Clock className="h-3.5 w-3.5" />, label: 'Needs Approval' },
    awaiting_approval: { cls: 'bg-amber-50 text-amber-800 border-amber-200', icon: <PauseCircle className="h-3.5 w-3.5" />, label: 'Awaiting Approval' },
    running: { cls: 'bg-blue-50 text-blue-700 border-blue-200', icon: <Clock className="h-3.5 w-3.5" />, label: 'Running' },
    retrying: { cls: 'bg-amber-50 text-amber-800 border-amber-200', icon: <Clock className="h-3.5 w-3.5" />, label: 'Retrying' },
    draft: { cls: 'bg-slate-100 text-slate-700 border-slate-200', icon: <Info className="h-3.5 w-3.5" />, label: 'Draft' },
    scheduled: { cls: 'bg-blue-50 text-blue-700 border-blue-200', icon: <Clock className="h-3.5 w-3.5" />, label: 'Scheduled' },
    unconfigured: { cls: 'bg-amber-50 text-amber-800 border-amber-200', icon: <AlertTriangle className="h-3.5 w-3.5" />, label: 'Unconfigured' },
    failed: { cls: 'bg-rose-50 text-rose-700 border-rose-200', icon: <XCircle className="h-3.5 w-3.5" />, label: 'Failed' },
    error: { cls: 'bg-rose-50 text-rose-700 border-rose-200', icon: <XCircle className="h-3.5 w-3.5" />, label: 'Error' },
    rejected: { cls: 'bg-rose-50 text-rose-700 border-rose-200', icon: <XCircle className="h-3.5 w-3.5" />, label: 'Rejected' },
    stopped: { cls: 'bg-slate-100 text-slate-700 border-slate-300', icon: <PauseCircle className="h-3.5 w-3.5" />, label: 'Stopped' },
    cancelled: { cls: 'bg-slate-100 text-slate-600 border-slate-200', icon: <XCircle className="h-3.5 w-3.5" />, label: 'Cancelled' },
  };
  const match = config[normalized] ?? {
    cls: 'bg-slate-100 text-slate-700 border-slate-200',
    icon: <Info className="h-3.5 w-3.5" />,
    label: status.replace(/_/g, ' '),
  };

  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium capitalize ${match.cls}`}>
      {match.icon}
      {match.label}
    </span>
  );
}

export function DemoBadge({ label = 'Demo Data' }: { label?: string }) {
  return (
    <span className="inline-flex items-center gap-1 rounded-full border border-violet-200 bg-violet-50 px-2 py-0.5 text-[11px] font-semibold text-violet-700">
      <FlaskConical className="h-3 w-3" />
      {label}
    </span>
  );
}

export function StatCard({
  label,
  value,
  subtext,
  icon,
  highlight,
}: {
  label: string;
  value: string;
  subtext?: string;
  icon: React.ReactNode;
  highlight?: 'indigo' | 'emerald' | 'amber' | 'rose';
}) {
  const accentMap = {
    indigo: 'bg-indigo-50 text-indigo-600',
    emerald: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    rose: 'bg-rose-50 text-rose-600',
  };
  const iconCls = accentMap[highlight ?? 'indigo'];
  return (
    <div className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-xs transition hover:border-slate-300">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
          <p className="mt-2 text-2xl font-bold tracking-tight text-slate-900">{value}</p>
          {subtext && <p className="mt-1 text-xs text-slate-500">{subtext}</p>}
        </div>
        <div className={`rounded-lg p-2.5 ${iconCls}`}>{icon}</div>
      </div>
    </div>
  );
}

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center">
      <div className="mb-3 rounded-full bg-slate-100 p-3 text-slate-500">{icon}</div>
      <h3 className="text-base font-semibold text-slate-900">{title}</h3>
      <p className="mt-1 max-w-md text-sm text-slate-500">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function SectionHeader({
  title,
  subtitle,
  actions,
}: {
  title: string;
  subtitle: string;
  actions?: React.ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">{title}</h1>
        <p className="mt-0.5 text-sm text-slate-500">{subtitle}</p>
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
}

/**
 * Accessible native <dialog> modal following Modern Web Guidance:
 * uses showModal(), aria-labelledby, closedby="any" + pointer fallback,
 * and no redundant role="dialog" or aria-modal attributes.
 */
export function ModalDialog({
  open,
  title,
  onClose,
  children,
  maxWidthClass = 'max-w-xl',
}: {
  open: boolean;
  title: string;
  onClose: () => void;
  children: React.ReactNode;
  maxWidthClass?: string;
}) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const titleId = useId();

  useEffect(() => {
    const el = dialogRef.current;
    if (!el) return;
    if (open && !el.open) {
      el.showModal();
    } else if (!open && el.open) {
      el.close();
    }
  }, [open]);

  useEffect(() => {
    const el = dialogRef.current;
    if (!el) return;
    const handleClose = () => {
      el.returnValue = '';
      onClose();
    };
    el.addEventListener('close', handleClose);
    return () => el.removeEventListener('close', handleClose);
  }, [onClose]);

  const handlePointerUp = (e: React.PointerEvent<HTMLDialogElement>) => {
    const el = dialogRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const outside =
      e.clientX < rect.left ||
      e.clientX > rect.right ||
      e.clientY < rect.top ||
      e.clientY > rect.bottom;
    if (outside) {
      el.close();
    }
  };

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      {...({ closedby: 'any' } as Record<string, string>)}
      onPointerUp={handlePointerUp}
      className={`m-auto w-[92vw] ${maxWidthClass} rounded-2xl border border-slate-200 bg-white p-0 text-slate-900 shadow-2xl`}
    >
      <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4">
        <h1 id={titleId} className="text-lg font-semibold text-slate-900">
          {title}
        </h1>
        <button
          type="button"
          onClick={() => dialogRef.current?.close()}
          aria-label="Close dialog"
          className="rounded-lg p-1.5 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
        >
          <X className="h-5 w-5" />
        </button>
      </div>
      <div className="max-h-[75vh] overflow-y-auto px-6 py-5">{children}</div>
    </dialog>
  );
}
