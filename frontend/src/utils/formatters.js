export function onlyDigits(value) {
  return String(value || '').replace(/\D/g, '');
}

export function formatPhoneMask(value) {
  const digits = onlyDigits(value).slice(0, 11);
  if (!digits) return '';
  if (digits.length <= 2) return `(${digits}`;
  if (digits.length <= 6) return `(${digits.slice(0, 2)}) ${digits.slice(2)}`;
  if (digits.length <= 10) {
    return `(${digits.slice(0, 2)}) ${digits.slice(2, 6)}-${digits.slice(6)}`;
  }
  return `(${digits.slice(0, 2)}) ${digits.slice(2, 7)}-${digits.slice(7)}`;
}

export function formatCpfCnpjMask(value) {
  const digits = onlyDigits(value).slice(0, 14);
  if (!digits) return '';
  if (digits.length <= 11) {
    return digits
      .replace(/^(\d{3})(\d)/, '$1.$2')
      .replace(/^(\d{3})\.(\d{3})(\d)/, '$1.$2.$3')
      .replace(/\.(\d{3})(\d)/, '.$1-$2');
  }
  return digits
    .replace(/^(\d{2})(\d)/, '$1.$2')
    .replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
    .replace(/\.(\d{3})(\d)/, '.$1/$2')
    .replace(/(\d{4})(\d)/, '$1-$2');
}

export function formatDateTimeBR(isoString) {
  if (!isoString) return '—';
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return '—';
  return new Intl.DateTimeFormat('pt-BR', {
    dateStyle: 'short',
    timeStyle: 'short',
  }).format(date);
}

export const STATUS_META = {
  recebido: {
    key: 'recebido',
    label: 'Recebido',
    cardBg: 'bg-sky-50 border-sky-300 hover:bg-sky-100',
    cardActive: 'ring-2 ring-[#0F1E36] bg-sky-100 border-sky-600',
    badgeClass: 'bg-sky-100 text-sky-950 border-sky-400',
    iconColor: 'text-sky-800',
  },
  em_analise: {
    key: 'em_analise',
    label: 'Em Análise',
    cardBg: 'bg-amber-50 border-amber-300 hover:bg-amber-100',
    cardActive: 'ring-2 ring-[#0F1E36] bg-amber-100 border-amber-600',
    badgeClass: 'bg-amber-100 text-amber-950 border-amber-400',
    iconColor: 'text-amber-800',
  },
  encaminhado: {
    key: 'encaminhado',
    label: 'Encaminhado',
    cardBg: 'bg-indigo-50 border-indigo-300 hover:bg-indigo-100',
    cardActive: 'ring-2 ring-[#0F1E36] bg-indigo-100 border-indigo-600',
    badgeClass: 'bg-indigo-100 text-indigo-950 border-indigo-400',
    iconColor: 'text-indigo-800',
  },
  concluido: {
    key: 'concluido',
    label: 'Concluído',
    cardBg: 'bg-emerald-50 border-emerald-300 hover:bg-emerald-100',
    cardActive: 'ring-2 ring-[#0F1E36] bg-emerald-100 border-emerald-600',
    badgeClass: 'bg-emerald-100 text-emerald-950 border-emerald-400',
    iconColor: 'text-emerald-800',
  },
};

export const STATUS_LIST = ['recebido', 'em_analise', 'encaminhado', 'concluido'];

export const CATEGORIA_OPTIONS = [
  { value: 'microcredito', label: 'Microcrédito' },
  { value: 'capacitacao', label: 'Capacitação' },
  { value: 'mentoria', label: 'Mentoria' },
  { value: 'regularizacao', label: 'Regularização' },
];

export const CATEGORIA_LABELS = {
  microcredito: 'Microcrédito',
  capacitacao: 'Capacitação',
  mentoria: 'Mentoria',
  regularizacao: 'Regularização',
};

export const CANAL_OPTIONS = [
  { value: 'presencial', label: 'Presencial' },
  { value: 'whatsapp', label: 'WhatsApp' },
  { value: 'indicacao', label: 'Indicação' },
];

export const CANAL_LABELS = {
  presencial: 'Presencial',
  whatsapp: 'WhatsApp',
  indicacao: 'Indicação',
};

export const PERFIL_LABELS = {
  analista: 'Analista',
  coordenador: 'Coordenador',
};
