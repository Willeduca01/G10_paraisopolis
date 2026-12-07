import React, { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { Lock } from 'lucide-react';
import Header from '../components/Header';
import AlertBanner from '../components/AlertBanner';
import { useAuth } from '../contexts/AuthContext';

export default function LoginPage() {
  const { isAuthenticated, login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [errorMsg, setErrorMsg] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrorMsg('');
    setSubmitting(true);
    try {
      await login(email.trim(), senha);
      navigate('/', { replace: true });
    } catch (err) {
      setErrorMsg(err?.message || 'Credenciais inválidas');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Header
        title="G10 Favelas — Demandas"
        subtitle="Paraisópolis • Gestão e Rastreabilidade"
      />

      <main className="mx-auto max-w-md px-4 py-8">
        <div className="rounded-2xl border border-slate-300 bg-white p-6 shadow-sm">
          <div className="mb-6 flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#0F1E36] text-white">
              <Lock className="h-5 w-5" aria-hidden="true" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-slate-900">Acesso da Equipe</h2>
              <p className="text-sm text-slate-600">
                Entre com seu e-mail institucional e senha.
              </p>
            </div>
          </div>

          {errorMsg && (
            <div className="mb-5">
              <AlertBanner
                variant="error"
                title="Não foi possível entrar"
                message={errorMsg}
              />
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label
                htmlFor="login-email"
                className="mb-1.5 block text-sm font-bold text-slate-900"
              >
                E-mail <span className="text-red-700">*</span>
              </label>
              <input
                id="login-email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                placeholder="nome@g10favelas.org"
              />
            </div>

            <div>
              <label
                htmlFor="login-senha"
                className="mb-1.5 block text-sm font-bold text-slate-900"
              >
                Senha <span className="text-red-700">*</span>
              </label>
              <input
                id="login-senha"
                type="password"
                required
                autoComplete="current-password"
                value={senha}
                onChange={(e) => setSenha(e.target.value)}
                className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                placeholder="Digite sua senha"
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="mt-2 inline-flex min-h-[48px] w-full items-center justify-center rounded-xl bg-[#0F1E36] px-4 py-3 text-base font-bold text-white shadow-sm hover:bg-[#1A2F52] disabled:opacity-60"
            >
              {submitting ? 'Entrando...' : 'Entrar'}
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}
