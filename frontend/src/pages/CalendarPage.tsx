import React, { useEffect, useState } from 'react';
import { Calendar, Plus, Send } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DemoBadge, EmptyState, ModalDialog, SectionHeader, StatusBadge } from '../components/ui';
import type { CalendarItem } from '../types';

export function CalendarPage() {
  const [items, setItems] = useState<CalendarItem[]>([]);
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState('');
  const [platform, setPlatform] = useState('LinkedIn');
  const [scheduledFor, setScheduledFor] = useState('2026-12-30T10:00');
  const [preview, setPreview] = useState('');
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    const list = await apiRequest<CalendarItem[]>('/calendar');
    setItems(list);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await apiRequest<CalendarItem>('/calendar', {
        method: 'POST',
        body: JSON.stringify({
          title,
          platform,
          scheduled_for: `${scheduledFor}:00Z`,
          content_preview: preview,
        }),
      });
      setOpen(false);
      setTitle('');
      setPreview('');
      setNotice('Post scheduled and submitted for publishing approval.');
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Scheduling failed.');
    }
  };

  const handlePublish = async (id: number) => {
    setError(null);
    setNotice(null);
    try {
      const res = await apiRequest<{ delivery: { message: string } }>(`/calendar/${id}/publish`, {
        method: 'POST',
      });
      setNotice(res.delivery.message);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Publishing blocked.');
    }
  };

  return (
    <div>
      <SectionHeader
        title="Social Media Calendar (Agent E)"
        subtitle="Schedule multi-platform posts with mandatory human approval before external publishing."
        actions={
          <button
            type="button"
            onClick={() => {
              setError(null);
              setOpen(true);
            }}
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Plus className="h-4 w-4" /> Schedule Post
          </button>
        }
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

      {items.length === 0 ? (
        <EmptyState
          icon={<Calendar className="h-6 w-6" />}
          title="Content calendar is empty"
          description="Schedule a post here or send one directly from Content Studio. All external publishing passes through your workspace approval policy."
          action={
            <button
              type="button"
              onClick={() => setOpen(true)}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Schedule First Post
            </button>
          }
        />
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="flex flex-col justify-between gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-xs sm:flex-row sm:items-center">
              <div className="max-w-2xl">
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge status={item.status} />
                  <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                    {item.platform}
                  </span>
                  <span className="text-xs text-slate-500">{item.scheduled_for}</span>
                  {item.is_demo && <DemoBadge />}
                </div>
                <h2 className="mt-2 text-sm font-bold text-slate-900">{item.title}</h2>
                <p className="mt-1 text-xs text-slate-600">{item.content_preview}</p>
                {item.external_ref && (
                  <p className="mt-1 text-[11px] text-emerald-700">External Ref: {item.external_ref}</p>
                )}
              </div>
              <div className="shrink-0">
                {item.status !== 'published' && (
                  <button
                    type="button"
                    onClick={() => handlePublish(item.id)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
                  >
                    <Send className="h-3.5 w-3.5" /> Publish Now
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <ModalDialog open={open} title="Schedule Social Media Post" onClose={() => setOpen(false)}>
        <form onSubmit={handleSchedule} method="post" className="space-y-3.5">
          <div>
            <label htmlFor="cal-title" className="mb-1 block text-xs font-medium text-slate-700">
              Post Title *
            </label>
            <input
              id="cal-title"
              required
              minLength={2}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="cal-platform" className="mb-1 block text-xs font-medium text-slate-700">
                Platform
              </label>
              <select
                id="cal-platform"
                value={platform}
                onChange={(e) => setPlatform(e.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="LinkedIn">LinkedIn</option>
                <option value="X">X (Twitter)</option>
                <option value="Instagram">Instagram</option>
                <option value="Facebook">Facebook</option>
              </select>
            </div>
            <div>
              <label htmlFor="cal-time" className="mb-1 block text-xs font-medium text-slate-700">
                Scheduled Date & Time
              </label>
              <input
                id="cal-time"
                type="datetime-local"
                required
                value={scheduledFor}
                onChange={(e) => setScheduledFor(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label htmlFor="cal-preview" className="mb-1 block text-xs font-medium text-slate-700">
              Post Copy *
            </label>
            <textarea
              id="cal-preview"
              required
              minLength={5}
              rows={4}
              value={preview}
              onChange={(e) => setPreview(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Schedule & Queue Approval
            </button>
          </div>
        </form>
      </ModalDialog>
    </div>
  );
}
