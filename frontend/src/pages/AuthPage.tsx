import React, { useState } from 'react';
import { Eye, EyeOff, Lock, ShieldCheck, Sparkles } from 'lucide-react';
import { apiRequest, setStoredToken } from '../api/client';
import type { User } from '../types';

export function AuthPage({ onAuthenticated }: { onAuthenticated: (user: User) => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('admin@openmarketing.dev');
  const [password, setPassword] = useState('ChangeMe123!');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const endpoint = mode === 'login' ? '/auth/login' : '/auth/register';
      const body =
        mode === 'login'
          ? { email, password }
          : { email, password, full_name: fullName };
      const res = await apiRequest<{ access_token: string; user: User }>(endpoint, {
        method: 'POST',
        body: JSON.stringify(body),
      });
      setStoredToken(res.access_token);
      onAuthenticated(res.user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col justify-center bg-gradient-to-br from-slate-950 via-slate-900 to-indigo-950 px-4 py-12">
      <div className="mx-auto w-full max-w-md">
        <div className="mb-8 text-center">
          <div className="mx-auto mb-3 inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-500/20 text-indigo-300 ring-1 ring-indigo-400/30">
            <Sparkles className="h-6 w-6" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-white">OpenMarketing Agent</h1>
          <p className="mt-1 text-sm text-slate-300">
            Open-Source Autonomous AI Marketing Operating System
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-white p-7 shadow-2xl">
          <div className="mb-6 flex rounded-lg bg-slate-100 p-1">
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError(null);
              }}
              className={`flex-1 rounded-md py-2 text-sm font-medium transition ${
                mode === 'login' ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Sign in
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('register');
                setError(null);
              }}
              className={`flex-1 rounded-md py-2 text-sm font-medium transition ${
                mode === 'register' ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Create account
            </button>
          </div>

          {error && (
            <div
              role="alert"
              aria-live="assertive"
              className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700"
            >
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} method="post" className="space-y-4">
            {mode === 'register' && (
              <div>
                <label htmlFor="auth-fullname" className="mb-1 block text-sm font-medium text-slate-700">
                  Full name <span aria-hidden="true" className="text-rose-600">*</span>
                </label>
                <input
                  id="auth-fullname"
                  name="full_name"
                  type="text"
                  autoComplete="name"
                  required
                  minLength={2}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 shadow-2xs"
                  placeholder="Alex Rivera"
                />
              </div>
            )}

            <div>
              <label htmlFor="auth-email" className="mb-1 block text-sm font-medium text-slate-700">
                Work email <span aria-hidden="true" className="text-rose-600">*</span>
              </label>
              <input
                id="auth-email"
                name="email"
                type="email"
                autoComplete="username"
                autoCorrect="off"
                autoCapitalize="none"
                spellCheck={false}
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 shadow-2xs"
                placeholder="you@company.com"
              />
            </div>

            <div>
              <div className="mb-1 flex items-center justify-between">
                <label htmlFor="auth-password" className="block text-sm font-medium text-slate-700">
                  Password <span aria-hidden="true" className="text-rose-600">*</span>
                </label>
                <button
                  type="button"
                  aria-pressed={showPassword}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  onClick={() => setShowPassword((prev) => !prev)}
                  className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:text-indigo-700"
                >
                  {showPassword ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
              <input
                id="auth-password"
                name="password"
                type={showPassword ? 'text' : 'password'}
                autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                required
                minLength={8}
                aria-describedby="auth-password-help"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 shadow-2xs"
              />
              <p id="auth-password-help" className="mt-1 text-xs text-slate-500">
                Minimum 8 characters. Protected with bcrypt and signed JWT sessions.
              </p>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:opacity-60"
            >
              <Lock className="h-4 w-4" />
              {submitting ? 'Authenticating...' : mode === 'login' ? 'Sign in to workspace' : 'Create account'}
            </button>
          </form>

          {mode === 'login' && (
            <div className="mt-5 rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
              <div className="flex items-center gap-1.5 font-semibold text-slate-800">
                <ShieldCheck className="h-4 w-4 text-emerald-600" />
                Local Development Quick-Start Account
              </div>
              <p className="mt-1">
                Email: <code className="rounded bg-slate-200 px-1 py-0.5 text-slate-900">admin@openmarketing.dev</code>
                {' · '}
                Password: <code className="rounded bg-slate-200 px-1 py-0.5 text-slate-900">ChangeMe123!</code>
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
