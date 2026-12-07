import React from 'react';
import { ChevronLeft, LogOut } from 'lucide-react';

export default function Header({
  title,
  subtitle = '',
  onBack = null,
  onLogout = null,
}) {
  return (
    <header className="sticky top-0 z-20 bg-[#0F1E36] text-white shadow-md">
      <div className="mx-auto flex max-w-2xl items-center justify-between gap-3 px-4 py-3">
        <div className="flex min-w-0 items-center gap-2">
          {onBack && (
            <button
              type="button"
              onClick={onBack}
              className="inline-flex min-h-[44px] min-w-[44px] shrink-0 items-center justify-center gap-1 rounded-lg border border-white/25 bg-white/10 px-3 text-sm font-semibold text-white hover:bg-white/20 focus-visible:ring-white"
              aria-label="Voltar"
            >
              <ChevronLeft className="h-5 w-5" aria-hidden="true" />
              <span>Voltar</span>
            </button>
          )}
          <div className="min-w-0">
            <h1 className="truncate text-lg font-bold leading-tight text-white">{title}</h1>
            {subtitle && (
              <p className="truncate text-xs font-medium text-slate-200">{subtitle}</p>
            )}
          </div>
        </div>

        {onLogout && (
          <button
            type="button"
            onClick={onLogout}
            className="inline-flex min-h-[44px] min-w-[44px] shrink-0 items-center justify-center gap-1.5 rounded-lg border border-white/30 bg-white/10 px-3 text-sm font-semibold text-white hover:bg-white/20 focus-visible:ring-white"
          >
            <LogOut className="h-4 w-4" aria-hidden="true" />
            <span>Sair</span>
          </button>
        )}
      </div>
    </header>
  );
}
