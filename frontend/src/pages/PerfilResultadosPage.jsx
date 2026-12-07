import React, { useCallback, useEffect, useState } from 'react';
import { useLocation, useNavigate, useParams } from 'react-router-dom';
import { Briefcase, Home, MapPin, Phone, Plus, User } from 'lucide-react';
import Header from '../components/Header';
import AlertBanner from '../components/AlertBanner';
import StatusBadge from '../components/StatusBadge';
import { api } from '../services/api';
import {
  CANAL_LABELS,
  CATEGORIA_LABELS,
  STATUS_LIST,
  STATUS_META,
  formatDateTimeBR,
  formatPhoneMask,
} from '../utils/formatters';

export default function PerfilResultadosPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const location = useLocation();

  const [perfil, setPerfil] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  const [statusUpdates, setStatusUpdates] = useState({});
  const [observacoes, setObservacoes] = useState({});
  const [updatingId, setUpdatingId] = useState('');

  const [banner, setBanner] = useState(() => {
    const state = location.state || {};
    if (state.createdSuccess) {
      return {
        variant: 'success',
        title: `Demanda registrada com sucesso! Status: ${state.statusLabel || 'Recebido'}`,
        message: 'A movimentação já está registrada na linha do tempo abaixo.',
      };
    }
    if (state.duplicateWarning) {
      return {
        variant: 'warning',
        title: state.duplicateWarning,
        message: 'Perfil existente carregado. Você pode consultar ou registrar uma nova demanda.',
      };
    }
    return null;
  });

  const loadPerfil = useCallback(async () => {
    setLoading(true);
    setErrorMsg('');
    try {
      const data = await api.getEmpreendedorPerfil(id);
      setPerfil(data);
      const initialSelects = {};
      data.demandas.forEach((d) => {
        initialSelects[d.id_demanda] = d.status_atual;
      });
      setStatusUpdates(initialSelects);
    } catch (err) {
      setErrorMsg(err?.message || 'Não foi possível carregar o perfil do empreendedor.');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    loadPerfil();
  }, [loadPerfil]);

  async function handleUpdateStatus(demanda) {
    const novoStatus = statusUpdates[demanda.id_demanda];
    if (!novoStatus || novoStatus === demanda.status_atual) {
      setErrorMsg('Escolha um novo status diferente do status atual para atualizar.');
      return;
    }
    setErrorMsg('');
    setUpdatingId(demanda.id_demanda);
    try {
      await api.updateDemandaStatus(demanda.id_demanda, {
        status_novo: novoStatus,
        observacao: (observacoes[demanda.id_demanda] || '').trim() || null,
      });
      setObservacoes((prev) => ({ ...prev, [demanda.id_demanda]: '' }));
      setBanner({
        variant: 'success',
        title: `Status atualizado para ${STATUS_META[novoStatus]?.label || novoStatus}!`,
        message: 'Evento registrado de forma imutável na linha do tempo.',
      });
      await loadPerfil();
    } catch (err) {
      setErrorMsg(err?.message || 'Erro ao atualizar o status da demanda.');
    } finally {
      setUpdatingId('');
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      <Header title="Perfil do Empreendedor" onBack={() => navigate('/')} />

      <main className="mx-auto max-w-2xl space-y-5 px-4 py-5">
        {banner && (
          <AlertBanner
            variant={banner.variant}
            title={banner.title}
            message={banner.message}
          />
        )}

        {errorMsg && (
          <AlertBanner variant="error" title="Atenção" message={errorMsg} />
        )}

        {loading ? (
          <div className="rounded-2xl border border-slate-300 bg-white p-6 text-center text-sm font-semibold text-slate-700">
            Carregando perfil e histórico...
          </div>
        ) : perfil ? (
          <>
            {/* Cartão Dados do Empreendedor */}
            <section className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm">
              <h2 className="mb-3 text-base font-extrabold text-[#0F1E36]">
                Dados do Empreendedor
              </h2>
              <div className="space-y-2.5 text-sm text-slate-800">
                <div className="flex items-center gap-2.5">
                  <User className="h-4 w-4 shrink-0 text-[#0F1E36]" aria-hidden="true" />
                  <span className="text-base font-bold text-slate-900">
                    {perfil.empreendedor.nome_completo}
                  </span>
                </div>
                <div className="flex items-center gap-2.5">
                  <Phone className="h-4 w-4 shrink-0 text-[#0F1E36]" aria-hidden="true" />
                  <span className="font-semibold">
                    {formatPhoneMask(perfil.empreendedor.telefone_whatsapp)}
                  </span>
                </div>
                <div className="flex items-center gap-2.5">
                  <Briefcase className="h-4 w-4 shrink-0 text-[#0F1E36]" aria-hidden="true" />
                  <span>
                    {perfil.empreendedor.setor_atividade}
                    {perfil.empreendedor.nome_negocio
                      ? ` — ${perfil.empreendedor.nome_negocio}`
                      : ''}
                  </span>
                </div>
                <div className="flex items-center gap-2.5">
                  <MapPin className="h-4 w-4 shrink-0 text-[#0F1E36]" aria-hidden="true" />
                  <span>{perfil.empreendedor.bairro_territorio}</span>
                </div>
              </div>
            </section>

            {/* Demandas e Controle Rápido de Status */}
            <section className="space-y-3">
              <h2 className="text-base font-extrabold text-[#0F1E36]">
                Demandas Vinculadas ({perfil.demandas.length})
              </h2>

              {perfil.demandas.length === 0 ? (
                <div className="rounded-2xl border border-slate-300 bg-white p-5 text-sm font-medium text-slate-700">
                  Nenhuma demanda registrada para este empreendedor.
                </div>
              ) : (
                perfil.demandas.map((dem) => (
                  <article
                    key={dem.id_demanda}
                    className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm space-y-3"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <p className="text-base font-extrabold text-slate-900">
                          {CATEGORIA_LABELS[dem.categoria] || dem.categoria}
                        </p>
                        <p className="text-xs font-medium text-slate-600">
                          Canal: {CANAL_LABELS[dem.canal_origem] || dem.canal_origem} • Aberta em{' '}
                          {formatDateTimeBR(dem.aberto_em)}
                        </p>
                      </div>
                      <StatusBadge status={dem.status_atual} />
                    </div>

                    <p className="text-sm text-slate-800">{dem.descricao}</p>

                    <p className="text-xs font-semibold text-slate-600">
                      Responsável: {dem.responsavel_nome || 'Equipe G10'}
                      {dem.concluido_em
                        ? ` • Concluída em ${formatDateTimeBR(dem.concluido_em)}`
                        : ''}
                    </p>

                    {/* Controle rápido para avançar status */}
                    <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-2.5">
                      <label
                        htmlFor={`status-${dem.id_demanda}`}
                        className="block text-xs font-bold uppercase tracking-wide text-slate-700"
                      >
                        Atualizar Status da Demanda
                      </label>
                      <select
                        id={`status-${dem.id_demanda}`}
                        value={statusUpdates[dem.id_demanda] || dem.status_atual}
                        onChange={(e) =>
                          setStatusUpdates((prev) => ({
                            ...prev,
                            [dem.id_demanda]: e.target.value,
                          }))
                        }
                        className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3 py-2 text-sm font-bold text-slate-900"
                      >
                        {STATUS_LIST.map((st) => (
                          <option key={st} value={st}>
                            {STATUS_META[st].label}
                          </option>
                        ))}
                      </select>

                      <label
                        htmlFor={`obs-${dem.id_demanda}`}
                        className="block text-xs font-bold text-slate-700"
                      >
                        Observação da movimentação (opcional)
                      </label>
                      <input
                        id={`obs-${dem.id_demanda}`}
                        type="text"
                        value={observacoes[dem.id_demanda] || ''}
                        onChange={(e) =>
                          setObservacoes((prev) => ({
                            ...prev,
                            [dem.id_demanda]: e.target.value,
                          }))
                        }
                        placeholder="Ex.: Encaminhado para parceiro de microcrédito"
                        className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3 py-2 text-sm text-slate-900"
                      />

                      <button
                        type="button"
                        disabled={
                          updatingId === dem.id_demanda ||
                          statusUpdates[dem.id_demanda] === dem.status_atual
                        }
                        onClick={() => handleUpdateStatus(dem)}
                        className="min-h-[44px] w-full rounded-xl bg-[#0F1E36] px-4 py-2 text-sm font-bold text-white hover:bg-[#1A2F52] disabled:opacity-50"
                      >
                        {updatingId === dem.id_demanda
                          ? 'Atualizando...'
                          : 'Salvar Novo Status'}
                      </button>
                    </div>
                  </article>
                ))
              )}
            </section>

            {/* Linha do Tempo de Atendimentos */}
            <section className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm">
              <h2 className="mb-4 text-base font-extrabold text-[#0F1E36]">
                Linha do Tempo de Atendimentos
              </h2>

              {perfil.linha_do_tempo.length === 0 ? (
                <p className="text-sm font-medium text-slate-600">
                  Nenhuma movimentação registrada ainda.
                </p>
              ) : (
                <ol className="space-y-4 border-l-2 border-slate-300 pl-4">
                  {perfil.linha_do_tempo.map((evento) => (
                    <li key={evento.id_historico} className="relative space-y-1.5">
                      <span
                        className="absolute -left-[21px] top-1.5 h-3 w-3 rounded-full border-2 border-white bg-[#0F1E36]"
                        aria-hidden="true"
                      />
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <StatusBadge status={evento.status_novo} />
                        <span className="text-xs font-semibold text-slate-600">
                          {formatDateTimeBR(evento.registrado_em)}
                        </span>
                      </div>
                      <p className="text-xs font-bold text-[#0F1E36]">
                        {CATEGORIA_LABELS[evento.categoria_demanda] || evento.categoria_demanda} •
                        Responsável: {evento.usuario_nome || 'Equipe G10'}
                      </p>
                      {evento.observacao && (
                        <p className="text-sm text-slate-800">{evento.observacao}</p>
                      )}
                    </li>
                  ))}
                </ol>
              )}
            </section>
          </>
        ) : null}
      </main>

      {/* Barra inferior fixa */}
      <div className="fixed inset-x-0 bottom-0 z-10 border-t border-slate-300 bg-white px-4 py-3 shadow-lg">
        <div className="mx-auto grid max-w-2xl grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => navigate('/')}
            className="inline-flex min-h-[48px] items-center justify-center gap-2 rounded-xl border-2 border-slate-400 bg-white px-3 py-2 text-sm font-bold text-slate-900 hover:bg-slate-100"
          >
            <Home className="h-4 w-4" aria-hidden="true" />
            <span>Voltar ao Início</span>
          </button>
          <button
            type="button"
            onClick={() => navigate(`/nova-demanda?empreendedorId=${id}`)}
            className="inline-flex min-h-[48px] items-center justify-center gap-2 rounded-xl bg-[#0F1E36] px-3 py-2 text-sm font-bold text-white hover:bg-[#1A2F52]"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            <span>+ Outra Demanda</span>
          </button>
        </div>
      </div>
    </div>
  );
}
