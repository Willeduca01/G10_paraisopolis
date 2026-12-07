import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import Header from '../components/Header';
import AlertBanner from '../components/AlertBanner';
import { StatusIcon } from '../components/StatusBadge';
import { api } from '../services/api';
import {
  clearFormDraft,
  loadFormDraft,
  saveFormDraft,
} from '../services/offlineQueue';
import {
  CANAL_OPTIONS,
  CATEGORIA_OPTIONS,
  STATUS_LIST,
  STATUS_META,
  formatCpfCnpjMask,
  formatPhoneMask,
  onlyDigits,
} from '../utils/formatters';

const INITIAL_FORM = {
  nome_completo: '',
  telefone_whatsapp: '',
  setor_atividade: '',
  bairro_territorio: 'Paraisópolis',
  nome_negocio: '',
  documento_cpf_cnpj: '',
  categoria: 'microcredito',
  canal_origem: 'presencial',
  descricao: '',
  status_inicial: 'recebido',
  observacao: '',
};

export default function NovaDemandaPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const existingEmpreendedorId = searchParams.get('empreendedorId');

  const [form, setForm] = useState(() => {
    if (!existingEmpreendedorId) {
      const saved = loadFormDraft();
      if (saved?.draft) {
        return { ...INITIAL_FORM, ...saved.draft };
      }
    }
    return INITIAL_FORM;
  });

  const [existingEmp, setExistingEmp] = useState(null);
  const [loadingEmp, setLoadingEmp] = useState(Boolean(existingEmpreendedorId));
  const [submitting, setSubmitting] = useState(false);

  const [duplicateAlert, setDuplicateAlert] = useState(null);
  const [offlineError, setOfflineError] = useState('');
  const [validationError, setValidationError] = useState('');

  useEffect(() => {
    if (!existingEmpreendedorId) return;
    let active = true;
    setLoadingEmp(true);
    api
      .getEmpreendedorPerfil(existingEmpreendedorId)
      .then((res) => {
        if (!active) return;
        setExistingEmp(res.empreendedor);
      })
      .catch((err) => {
        if (!active) return;
        setValidationError(err?.message || 'Não foi possível carregar o empreendedor.');
      })
      .finally(() => {
        if (active) setLoadingEmp(false);
      });
    return () => {
      active = false;
    };
  }, [existingEmpreendedorId]);

  useEffect(() => {
    if (!existingEmpreendedorId) {
      saveFormDraft(form, Boolean(offlineError));
    }
  }, [form, existingEmpreendedorId, offlineError]);

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function submitForm(e) {
    if (e) e.preventDefault();
    setDuplicateAlert(null);
    setOfflineError('');
    setValidationError('');

    if (!form.descricao.trim() || form.descricao.trim().length < 3) {
      setValidationError('Preencha a descrição da demanda com pelo menos 3 caracteres.');
      return;
    }

    setSubmitting(true);
    try {
      if (existingEmpreendedorId && existingEmp) {
        const demanda = await api.createDemanda({
          id_empreendedor: existingEmp.id_empreendedor,
          categoria: form.categoria,
          descricao: form.descricao.trim(),
          canal_origem: form.canal_origem,
          status_inicial: form.status_inicial,
          observacao: form.observacao.trim() || null,
        });
        clearFormDraft();
        navigate(`/empreendedores/${existingEmp.id_empreendedor}`, {
          state: {
            createdSuccess: true,
            statusLabel: STATUS_META[demanda.status_atual]?.label || 'Recebido',
          },
        });
        return;
      }

      const phoneDigits = onlyDigits(form.telefone_whatsapp);
      if (phoneDigits.length < 10 || phoneDigits.length > 11) {
        setValidationError('Informe um Telefone / WhatsApp válido com DDD (10 ou 11 dígitos).');
        setSubmitting(false);
        return;
      }

      const docDigits = onlyDigits(form.documento_cpf_cnpj);
      const payload = {
        empreendedor: {
          nome_completo: form.nome_completo.trim(),
          telefone_whatsapp: phoneDigits,
          setor_atividade: form.setor_atividade.trim(),
          bairro_territorio: form.bairro_territorio.trim() || 'Paraisópolis',
          nome_negocio: form.nome_negocio.trim() || null,
          documento_cpf_cnpj: docDigits || null,
        },
        demanda: {
          categoria: form.categoria,
          descricao: form.descricao.trim(),
          canal_origem: form.canal_origem,
          status_inicial: form.status_inicial,
          observacao: form.observacao.trim() || null,
        },
      };

      const res = await api.createDemandaCompleta(payload);
      clearFormDraft();
      navigate(`/empreendedores/${res.empreendedor.id_empreendedor}`, {
        state: {
          createdSuccess: true,
          statusLabel: STATUS_META[res.demanda.status_atual]?.label || 'Recebido',
        },
      });
    } catch (err) {
      if (err?.isNetworkError) {
        saveFormDraft(form, true);
        setOfflineError(err.message);
      } else if (err?.status === 409 && err?.data?.empreendedor_existente) {
        const dupTitle =
          err.data.campo_duplicado === 'documento_cpf_cnpj'
            ? 'Alerta de duplicidade: CPF/CNPJ já cadastrado'
            : 'Alerta de duplicidade: Telefone já cadastrado';
        setDuplicateAlert({
          title: dupTitle,
          empreendedor: err.data.empreendedor_existente,
        });
      } else {
        setValidationError(err?.message || 'Verifique os dados informados.');
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 pb-10">
      <Header title="Nova Demanda" onBack={() => navigate('/')} />

      <main className="mx-auto max-w-2xl space-y-5 px-4 py-5">
        {offlineError && (
          <AlertBanner
            variant="warning"
            title="Falha de conexão (4G instável)"
            message={offlineError}
            actionLabel={submitting ? 'Reenviando...' : 'Tentar Reenviar Agora'}
            onAction={() => submitForm(null)}
          />
        )}

        {duplicateAlert && (
          <AlertBanner
            variant="warning"
            title={duplicateAlert.title}
            message={`Já existe cadastro para ${duplicateAlert.empreendedor.nome_completo} (${formatPhoneMask(
              duplicateAlert.empreendedor.telefone_whatsapp
            )}).`}
            actionLabel="Abrir Perfil"
            onAction={() =>
              navigate(`/empreendedores/${duplicateAlert.empreendedor.id_empreendedor}`, {
                state: { duplicateWarning: duplicateAlert.title },
              })
            }
          />
        )}

        {validationError && (
          <AlertBanner
            variant="error"
            title="Não foi possível salvar"
            message={validationError}
          />
        )}

        <form onSubmit={submitForm} className="space-y-5">
          {/* Seção 1: Dados do Empreendedor */}
          <section className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm">
            <h2 className="mb-4 text-base font-extrabold text-[#0F1E36]">
              Dados do Empreendedor
            </h2>

            {loadingEmp ? (
              <p className="text-sm font-medium text-slate-700">Carregando empreendedor...</p>
            ) : existingEmp ? (
              <div className="rounded-xl border border-slate-300 bg-slate-50 p-3.5">
                <p className="text-base font-bold text-slate-900">{existingEmp.nome_completo}</p>
                <p className="mt-1 text-sm text-slate-700">
                  WhatsApp: {formatPhoneMask(existingEmp.telefone_whatsapp)} •{' '}
                  {existingEmp.setor_atividade} ({existingEmp.bairro_territorio})
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                <div>
                  <label
                    htmlFor="emp-nome"
                    className="mb-1.5 block text-sm font-bold text-slate-900"
                  >
                    Nome Completo <span className="text-red-700">*</span>
                  </label>
                  <input
                    id="emp-nome"
                    type="text"
                    required
                    value={form.nome_completo}
                    onChange={(e) => updateField('nome_completo', e.target.value)}
                    className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                    placeholder="Ex.: Maria Aparecida da Silva"
                  />
                </div>

                <div>
                  <label
                    htmlFor="emp-telefone"
                    className="mb-1.5 block text-sm font-bold text-slate-900"
                  >
                    Telefone / WhatsApp <span className="text-red-700">*</span>
                  </label>
                  <input
                    id="emp-telefone"
                    type="tel"
                    inputMode="numeric"
                    required
                    aria-describedby="emp-telefone-hint"
                    value={form.telefone_whatsapp}
                    onChange={(e) =>
                      updateField('telefone_whatsapp', formatPhoneMask(e.target.value))
                    }
                    className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                    placeholder="(11) 99999-0000"
                  />
                  <p id="emp-telefone-hint" className="mt-1 text-xs font-medium text-slate-600">
                    Digite apenas números com DDD
                  </p>
                </div>

                <div>
                  <label
                    htmlFor="emp-setor"
                    className="mb-1.5 block text-sm font-bold text-slate-900"
                  >
                    Setor de Atividade <span className="text-red-700">*</span>
                  </label>
                  <input
                    id="emp-setor"
                    type="text"
                    required
                    value={form.setor_atividade}
                    onChange={(e) => updateField('setor_atividade', e.target.value)}
                    className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                    placeholder="Ex.: Alimentação, Beleza, Costura, Serviços"
                  />
                </div>

                <div>
                  <label
                    htmlFor="emp-bairro"
                    className="mb-1.5 block text-sm font-bold text-slate-900"
                  >
                    Bairro / Território <span className="text-red-700">*</span>
                  </label>
                  <input
                    id="emp-bairro"
                    type="text"
                    required
                    value={form.bairro_territorio}
                    onChange={(e) => updateField('bairro_territorio', e.target.value)}
                    className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                  />
                </div>

                <div>
                  <label
                    htmlFor="emp-negocio"
                    className="mb-1.5 block text-sm font-bold text-slate-900"
                  >
                    Nome do Negócio (opcional)
                  </label>
                  <input
                    id="emp-negocio"
                    type="text"
                    value={form.nome_negocio}
                    onChange={(e) => updateField('nome_negocio', e.target.value)}
                    className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                    placeholder="Ex.: Marmitaria da Comunidade"
                  />
                </div>

                <div>
                  <label
                    htmlFor="emp-doc"
                    className="mb-1.5 block text-sm font-bold text-slate-900"
                  >
                    CPF / CNPJ (opcional)
                  </label>
                  <input
                    id="emp-doc"
                    type="text"
                    inputMode="numeric"
                    value={form.documento_cpf_cnpj}
                    onChange={(e) =>
                      updateField('documento_cpf_cnpj', formatCpfCnpjMask(e.target.value))
                    }
                    className="min-h-[44px] w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                    placeholder="Somente se informado pelo empreendedor"
                  />
                </div>
              </div>
            )}
          </section>

          {/* Seção 2: Detalhes da Demanda */}
          <section className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm space-y-4">
            <h2 className="text-base font-extrabold text-[#0F1E36]">Detalhes da Demanda</h2>

            <div>
              <span className="mb-2 block text-sm font-bold text-slate-900">
                Categoria <span className="text-red-700">*</span>
              </span>
              <div className="grid grid-cols-2 gap-2.5" role="group" aria-label="Categoria">
                {CATEGORIA_OPTIONS.map((opt) => {
                  const active = form.categoria === opt.value;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      aria-pressed={active}
                      onClick={() => updateField('categoria', opt.value)}
                      className={`min-h-[48px] rounded-xl border-2 px-3 py-2.5 text-sm font-bold transition ${
                        active
                          ? 'border-[#0F1E36] bg-[#0F1E36] text-white'
                          : 'border-slate-300 bg-white text-slate-900 hover:border-slate-500'
                      }`}
                    >
                      {opt.label}
                    </button>
                  );
                })}
              </div>
            </div>

            <div>
              <span className="mb-2 block text-sm font-bold text-slate-900">
                Canal de Origem <span className="text-red-700">*</span>
              </span>
              <div className="grid grid-cols-3 gap-2" role="group" aria-label="Canal de Origem">
                {CANAL_OPTIONS.map((opt) => {
                  const active = form.canal_origem === opt.value;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      aria-pressed={active}
                      onClick={() => updateField('canal_origem', opt.value)}
                      className={`min-h-[48px] rounded-xl border-2 px-2 py-2.5 text-sm font-bold transition ${
                        active
                          ? 'border-[#0F1E36] bg-[#0F1E36] text-white'
                          : 'border-slate-300 bg-white text-slate-900 hover:border-slate-500'
                      }`}
                    >
                      {opt.label}
                    </button>
                  );
                })}
              </div>
            </div>

            <div>
              <label
                htmlFor="demanda-descricao"
                className="mb-1.5 block text-sm font-bold text-slate-900"
              >
                Descrição <span className="text-red-700">*</span>
              </label>
              <textarea
                id="demanda-descricao"
                required
                rows={3}
                value={form.descricao}
                onChange={(e) => updateField('descricao', e.target.value)}
                className="w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                placeholder="Descreva a necessidade de apoio informada pelo empreendedor"
              />
            </div>
          </section>

          {/* Seção 3: Status do Atendimento */}
          <section className="rounded-2xl border border-slate-300 bg-white p-4 shadow-sm space-y-4">
            <h2 className="text-base font-extrabold text-[#0F1E36]">Status do Atendimento</h2>

            <div>
              <span className="mb-2 block text-sm font-bold text-slate-900">
                Status Inicial <span className="text-red-700">*</span>
              </span>
              <div
                className="grid grid-cols-2 gap-2.5"
                role="group"
                aria-label="Status do Atendimento"
              >
                {STATUS_LIST.map((statusKey) => {
                  const meta = STATUS_META[statusKey];
                  const active = form.status_inicial === statusKey;
                  return (
                    <button
                      key={statusKey}
                      type="button"
                      aria-pressed={active}
                      onClick={() => updateField('status_inicial', statusKey)}
                      className={`flex min-h-[52px] items-center justify-center gap-2 rounded-xl border-2 px-3 py-2.5 text-sm font-bold transition ${
                        active ? meta.cardActive : meta.cardBg
                      }`}
                    >
                      <StatusIcon status={statusKey} className={`h-4 w-4 ${meta.iconColor}`} />
                      <span className="text-slate-900">{meta.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div>
              <label
                htmlFor="demanda-observacao"
                className="mb-1.5 block text-sm font-bold text-slate-900"
              >
                Observação (opcional)
              </label>
              <textarea
                id="demanda-observacao"
                rows={2}
                value={form.observacao}
                onChange={(e) => updateField('observacao', e.target.value)}
                className="w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-base text-slate-900"
                placeholder="Anotações de triagem ou encaminhamento"
              />
            </div>
          </section>

          {/* Rodapé */}
          <div className="grid grid-cols-2 gap-3 pt-1">
            <button
              type="button"
              onClick={() => navigate('/')}
              className="min-h-[48px] rounded-xl border-2 border-slate-400 bg-white px-4 py-3 text-base font-bold text-slate-900 hover:bg-slate-100"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={submitting || loadingEmp}
              className="min-h-[48px] rounded-xl bg-[#0F1E36] px-4 py-3 text-base font-bold text-white shadow-md hover:bg-[#1A2F52] disabled:opacity-60"
            >
              {submitting ? 'Salvando...' : 'Salvar Demanda'}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}
