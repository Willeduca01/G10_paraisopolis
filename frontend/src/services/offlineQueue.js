const DRAFT_KEY = 'g10_nova_demanda_draft_v1';

export function saveFormDraft(draft, pendingSync = false) {
  try {
    localStorage.setItem(
      DRAFT_KEY,
      JSON.stringify({
        draft,
        pendingSync,
        savedAt: new Date().toISOString(),
      })
    );
  } catch {
    // Ignora falha caso armazenamento local esteja indisponível
  }
}

export function loadFormDraft() {
  try {
    const raw = localStorage.getItem(DRAFT_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function clearFormDraft() {
  try {
    localStorage.removeItem(DRAFT_KEY);
  } catch {
    // No-op
  }
}
