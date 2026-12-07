import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Clock, Plus, Search, TrendingUp, UserCheck } from 'lucide-react';
import Header from '../components/Header';
import AlertBanner from '../components/AlertBanner';
import DemandCard from '../components/DemandCard';
import { StatusIcon } from '../components/StatusBadge';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';
import { loadFormDraft } from '../services/offlineQueue';
import {
  PERFIL_LABELS,
  STATUS_LIST,
  STATUS_META,
  formatPhoneMask,
} from '../utils/formatters';

const PAGE_SIZE = 10;

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [searchInput, setSearchInput] = useState('');
  const [debouncedQuery, setDebouncedQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [offset, setOffset] = useState(0);

  const [indicadores, setIndicadores] = useState(null);
  const [demandasData, setDemandasData] = useState({ items: [], total: 0 });
  const [empreendedoresMatch, setEmpreendedoresMatch] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  const pendingDraft = loadFormDraft();

  useEffect(() => {
    const timer = window.setTimeout(() => {
      setDebouncedQuery(searchInput.trim());
      setOffset(0);
    }, 300);
    return () => window.clearTimeout(timer);
  }, [searchInput]);

  const fetchDashboard = useCallback(async () => {
    setLoading(true);
    setErrorMsg('');
    try {
      const promises = [
        api.getIndicadores(),
        api.listDemandas({
          status: statusFilter,
          q: debouncedQuery,
          limit: PAGE_SIZE,
          offset,
        }),
      ];

      if (debouncedQuery) {
        promises.push(api.searchEmpreendedores({ q: debouncedQuery, limit: 5, offset: 0 }));
      }

      const [indRes, demRes, empRes] = await Promise.all(promises);
      setIndicadores(indRes);
      setDemandasData(demRes);
      setEmpreendedoresMatch(empRes ? empRes.items : []);
    } catch (err) {
      setErrorMsg(err?.message || 'Erro ao carregar demandas e indicadores.');
    } finally {
      setLoading(false);
    }
  }, [statusFilter, debouncedQuery, offset]);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  function handleToggleStatus(statusKey) {
    setStatusFilter((prev) => (prev === statusKey ? '' : statusKey));
    setOffset(0);
  }

  function handleLogout() {
    logout();
    navigate('/login', { replace: true });
  }

  const perfilLabel = user?.perfil ? PERFIL_LABELS[user.perfil] || user.perfil : '';
  const subtitle = user ? `${user.nome} (${perfilLabel})` : '';
  const porStatus = indicadores?.por_status || {};

  return (
    <div className="min-h-screen bg-slate-50 pb-8">
      <Header title="G10 Favelas — Demandas" subtitle={subtitle} onLogout={handleLogout} />

      <main className="mx-auto max-w-2xl space-y-5 px-4 py-5">
        {pendingDraft?.pendingSync && (
          <AlertBanner
            variant="warning"
            title="Existe um formulário aguardando reenvio"
            message="Os dados digitados durante queda de rede estão salvos neste aparelho."
            actionLabel="Continuar e Reenviar"
            onAction={() => navigate('/nova-demanda')}
          />
        )}

        {errorMsg && (
          <AlertBanner
            variant="error"
            title="Falha ao atualizar painel"
            message={errorMsg}
            actionLabel="Tentar novamente"
            onAction={fetchDashboard}
          />
        )}

        {/* Busca por nome ou WhatsApp */}
        <section className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm">
          <label
            htmlFor="dashboard-search"
            className="mb-1.5 block text-sm font-bold text-slate-900"
          >
            Buscar empreendedor (nome ou WhatsApp)
          </label>
          <div className="relative">
            <Search
              className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-500"
              aria-hidden="true"
            />
            <input
              id="dashboard-search"
              type="search"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="Ex.: Pedro Henrique ou (11) 99999-0102"
              className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white py-2.5 pl-10 pr-4 text-base text-slate-900"
            />
          </div>

          {debouncedQuery && empreendedoresMatch.length > 0 && (
            <div className="mt-3 space-y-2 border-t border-slate-200 pt-3">
              <p className="text-xs font-bold uppercase tracking-wide text-slate-600">
                Empreendedores encontrados
              </p>
              {empreendedoresMatch.map((emp) => (
                <button
                  key={emp.id_empreendedor}
                  type="button"
                  onClick={() => navigate(`/empreendedores/${emp.id_empreendedor}`)}
                  className="flex min-h-[44px] w-full items-center justify-between gap-2 rounded-xl border border-slate-300 bg-slate-50 px-3 py-2 text-left hover:border-[#0F1E36] hover:bg-slate-100"
                >
                  <div className="flex min-w-0 items-center gap-2">
                    <UserCheck className="h-4 w-4 shrink-0 text-[#0F1E36]" aria-hidden="true" />
                    <span className="truncate text-sm font-bold text-slate-900">
                      {emp.nome_completo}
                    </span>
                  </div>
                  <span className="shrink-0 text-xs font-semibold text-slate-700">
                    {formatPhoneMask(emp.telefone_whatsapp)}
                  </span>
                </button>
              ))}
            </div>
          )}
        </section>

        {/* Grade 2x2 de cartões de status */}
        <section aria-label="Resumo por status das demandas">
          <div className="grid grid-cols-2 gap-3">
            {STATUS_LIST.map((key) => {
              const meta = STATUS_META[key];
              const isSelected = statusFilter === key;
              const count = porStatus[key] ?? 0;

              return (
                <button
                  key={key}
                  type="button"
                  aria-pressed={isSelected}
                  onClick={() => handleToggleStatus(key)}
                  className={`flex min-h-[88px] flex-col justify-between rounded-2xl border-2 p-3.5 text-left shadow-sm transition ${
                    isSelected ? meta.cardActive : meta.cardBg
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <StatusIcon status={key} className={`h-5 w-5 ${meta.iconColor}`} />
                    <span className="text-2xl font-extrabold text-slate-900">{count}</span>
                  </div>
                  <span className="mt-2 text-sm font-bold text-slate-900">{meta.label}</span>
                </button>
              );
            })}
          </div>

          {indicadores && (
            <div className="mt-3 grid grid-cols-2 gap-3 rounded-xl border border-slate-300 bg-white p-3 shadow-sm">
              <div className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5 shrink-0 text-emerald-800" aria-hidden="true" />
                <div>
                  <p className="text-xs font-semibold text-slate-600">Taxa de Conclusão</p>
                  <p className="text-sm font-extrabold text-slate-900">
                    {indicadores.taxa_conclusao_percentual}%
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Clock className="h-5 w-5 shrink-0 text-indigo-800" aria-hidden="true" />
                <div>
                  <p className="text-xs font-semibold text-slate-600">Triagem Média</p>
                  <p className="text-sm font-extrabold text-slate-900">
                    {indicadores.tempo_medio_triagem?.formatado || '0min'}
                  </p>
                </div>
              </div>
            </div>
          )}
        </section>

        {/* Botão primário em largura total */}
        <button
          type="button"
          onClick={() => navigate('/nova-demanda')}
          className="inline-flex min-h-[52px] w-full items-center justify-center gap-2 rounded-2xl bg-[#0F1E36] px-5 py-3.5 text-base font-bold text-white shadow-md hover:bg-[#1A2F52]"
        >
          <Plus className="h-5 w-5" aria-hidden="true" />
          <span>+ Nova Demanda</span>
        </button>

        {/* Lista Demandas Recentes */}
        <section aria-labelledby="demandas-recentes-heading" className="space-y-3">
          <div className="flex items-center justify-between gap-2">
            <h2 id="demandas-recentes-heading" className="text-lg font-extrabold text-slate-900">
              Demandas Recentes
            </h2>
            {statusFilter && (
              <button
                type="button"
                onClick={() => {
                  setStatusFilter('');
                  setOffset(0);
                }}
                className="min-h-[44px] rounded-lg px-3 text-sm font-bold text-[#0F1E36] underline"
              >
                Limpar filtro ({STATUS_META[statusFilter]?.label})
              </button>
            )}
          </div>

          {loading ? (
            <div className="rounded-xl border border-slate-300 bg-white p-6 text-center text-sm font-semibold text-slate-700">
              Carregando demandas...
            </div>
          ) : demandasData.items.length === 0 ? (
            <div className="rounded-xl border border-slate-300 bg-white p-6 text-center text-sm font-medium text-slate-700">
              Nenhuma demanda encontrada para o filtro selecionado.
            </div>
          ) : (
            <div className="space-y-3">
              {demandasData.items.map((demanda) => (
                <DemandCard
                  key={demanda.id_demanda}
                  demanda={demanda}
                  onOpen={(empId) => navigate(`/empreendedores/${empId}`)}
                />
              ))}
            </div>
          )}

          {demandasData.total > PAGE_SIZE && (
            <div className="flex items-center justify-between pt-2">
              <button
                type="button"
                disabled={offset === 0}
                onClick={() => setOffset((prev) => Math.max(0, prev - PAGE_SIZE))}
                className="min-h-[44px] min-w-[44px] rounded-xl border border-slate-400 bg-white px-4 text-sm font-bold text-slate-900 disabled:opacity-50"
              >
                Anterior
              </button>
              <span className="text-xs font-bold text-slate-700">
                Mostrando {offset + 1}–{Math.min(offset + PAGE_SIZE, demandasData.total)} de{' '}
                {demandasData.total}
              </span>
              <button
                type="button"
                disabled={offset + PAGE_SIZE >= demandasData.total}
                onClick={() => setOffset((prev) => prev + PAGE_SIZE)}
                className="min-h-[44px] min-w-[44px] rounded-xl border border-slate-400 bg-white px-4 text-sm font-bold text-slate-900 disabled:opacity-50"
              >
                Próxima
              </button>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
