import React from 'react';
import { AlertCircle, AlertTriangle, CheckCircle2, Info } from 'lucide-react';

const VARIANTS = {
  success: {
    container: 'border-emerald-500 bg-emerald-50 text-emerald-950',
    button: 'bg-emerald-800 text-white hover:bg-emerald-900',
    Icon: CheckCircle2,
  },
  warning: {
    container: 'border-amber-500 bg-amber-50 text-amber-950',
    button: 'bg-amber-900 text-white hover:bg-amber-950',
    Icon: AlertTriangle,
  },
  error: {
    container: 'border-red-500 bg-red-50 text-red-950',
    button: 'bg-red-800 text-white hover:bg-red-900',
    Icon: AlertCircle,
  },
  info: {
    container: 'border-sky-500 bg-sky-50 text-sky-950',
    button: 'bg-sky-900 text-white hover:bg-sky-950',
    Icon: Info,
  },
};

export default function AlertBanner({
  variant = 'info',
  title,
  message = '',
  actionLabel = '',
  onAction = null,
}) {
  const style = VARIANTS[variant] || VARIANTS.info;
  const Icon = style.Icon;

  return (
    <div
      role="alert"
      className={`rounded-xl border-2 p-4 shadow-sm ${style.container}`}
    >
      <div className="flex items-start gap-3">
        <Icon className="mt-0.5 h-5 w-5 shrink-0" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <p className="text-sm font-bold leading-snug">{title}</p>
          {message && <p className="mt-1 text-sm font-medium">{message}</p>}
          {actionLabel && onAction && (
            <button
              type="button"
              onClick={onAction}
              className={`mt-3 inline-flex min-h-[44px] min-w-[44px] items-center justify-center rounded-lg px-4 py-2 text-sm font-bold ${style.button}`}
            >
              {actionLabel}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
