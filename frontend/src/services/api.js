const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');
const TOKEN_KEY = 'g10_access_token';
const REQUEST_TIMEOUT_MS = 15000;

let unauthorizedHandler = null;

export function setUnauthorizedHandler(handler) {
  unauthorizedHandler = handler;
}

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export class ApiError extends Error {
  constructor(message, { status = 0, code = 'ERROR', data = null, isNetworkError = false } = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.data = data;
    this.isNetworkError = isNetworkError;
  }
}

async function request(path, options = {}) {
  const { method = 'GET', body = null, skipAuthRedirect = false } = options;
  const headers = {};
  const token = getStoredToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (body !== null) {
    headers['Content-Type'] = 'application/json';
  }

  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: body !== null ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
  } catch (err) {
    window.clearTimeout(timeoutId);
    const msg =
      err?.name === 'AbortError'
        ? 'Tempo limite excedido pela rede. Seus dados foram mantidos localmente.'
        : 'Sem conexão com o servidor (rede 4G instável ou offline). Seus dados foram salvos neste aparelho.';
    throw new ApiError(msg, { isNetworkError: true, code: 'NETWORK_ERROR' });
  }
  window.clearTimeout(timeoutId);

  let data = null;
  const contentType = response.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    try {
      data = await response.json();
    } catch {
      data = null;
    }
  }

  if (!response.ok) {
    if (response.status === 401 && !skipAuthRedirect && unauthorizedHandler) {
      unauthorizedHandler();
    }
    const detail = data?.detail || `Erro HTTP ${response.status}`;
    throw new ApiError(detail, {
      status: response.status,
      code: data?.code || 'HTTP_ERROR',
      data,
      isNetworkError: false,
    });
  }

  return data;
}

export const api = {
  login(email, senha) {
    return request('/auth/login', {
      method: 'POST',
      body: { email, senha },
      skipAuthRedirect: true,
    });
  },
  getMe() {
    return request('/auth/me');
  },
  getIndicadores(mes = '') {
    const query = mes ? `?mes=${encodeURIComponent(mes)}` : '';
    return request(`/indicadores${query}`);
  },
  listDemandas({ status = '', q = '', limit = 20, offset = 0 } = {}) {
    const params = new URLSearchParams();
    if (status) params.set('status', status);
    if (q) params.set('q', q);
    params.set('limit', String(limit));
    params.set('offset', String(offset));
    return request(`/demandas?${params.toString()}`);
  },
  searchEmpreendedores({ q = '', limit = 10, offset = 0 } = {}) {
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    params.set('limit', String(limit));
    params.set('offset', String(offset));
    return request(`/empreendedores?${params.toString()}`);
  },
  getEmpreendedorPerfil(id) {
    return request(`/empreendedores/${encodeURIComponent(id)}`);
  },
  createDemandaCompleta(payload) {
    return request('/demandas/completa', {
      method: 'POST',
      body: payload,
    });
  },
  createDemanda(payload) {
    return request('/demandas', {
      method: 'POST',
      body: payload,
    });
  },
  updateDemandaStatus(idDemanda, payload) {
    return request(`/demandas/${encodeURIComponent(idDemanda)}/status`, {
      method: 'PATCH',
      body: payload,
    });
  },
};
