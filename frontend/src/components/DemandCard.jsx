import React from 'react';
import { ChevronRight } from 'lucide-react';
import { CATEGORIA_LABELS, formatDateTimeBR, formatPhoneMask } from '../utils/formatters';
import StatusBadge from './StatusBadge';

export default function DemandCard({ demanda, onOpen }) {
  const categoriaLabel = CATEGORIA_LABELS[demanda.categoria] || demanda.categoria;

  return (
    <button
      type="button"
      onClick={() => onOpen(demanda.id_empreendedor)}
      className="w-full min-h-[44px] rounded-xl border border-slate-300 bg-white p-4 text-left shadow-sm transition hover:border-[#0F1E36] hover:bg-slate-50"
    >
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0 flex-1">
          <p className="truncate text-base font-bold text-slate-900">
            {demanda.empreendedor_nome || 'Empreendedor'}
          </p>
          <p className="mt-0.5 text-sm font-semibold text-[#0F1E36]">
            {categoriaLabel}
          </p>
        </div>
        <ChevronRight className="mt-1 h-5 w-5 shrink-0 text-slate-600" aria-hidden="true" />
      </div>

      <p className="mt-2 line-clamp-2 text-sm text-slate-700">{demanda.descricao}</p>

      <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
        <StatusBadge status={demanda.status_atual} />
        <span className="text-xs font-medium text-slate-600">
          {demanda.empreendedor_telefone
            ? `${formatPhoneMask(demanda.empreendedor_telefone)} • `
            : ''}
          {formatDateTimeBR(demanda.aberto_em)}
        </span>
      </div>
    </button>
  );
}
