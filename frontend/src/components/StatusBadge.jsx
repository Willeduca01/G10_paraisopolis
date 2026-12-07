import React from 'react';
import { ArrowRightCircle, CheckCircle2, Inbox, Search } from 'lucide-react';
import { STATUS_META } from '../utils/formatters';

const ICONS = {
  recebido: Inbox,
  em_analise: Search,
  encaminhado: ArrowRightCircle,
  concluido: CheckCircle2,
};

export function StatusIcon({ status, className = 'h-4 w-4' }) {
  const IconComponent = ICONS[status] || Inbox;
  return <IconComponent className={className} aria-hidden="true" />;
}

export default function StatusBadge({ status }) {
  const meta = STATUS_META[status] || STATUS_META.recebido;

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-bold ${meta.badgeClass}`}
    >
      <StatusIcon status={meta.key} className={`h-3.5 w-3.5 ${meta.iconColor}`} />
      <span>{meta.label}</span>
    </span>
  );
}
