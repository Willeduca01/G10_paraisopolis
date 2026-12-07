"""Validadores de segurança (anti-XSS) e normalização de telefone/documento."""

import re

_HTML_TAG_RE = re.compile(r"<\s*/?\s*[a-zA-Z!][^>]*>", re.IGNORECASE)
_SCRIPT_FRAGMENT_RE = re.compile(r"<\s*script\b|</\s*script\b", re.IGNORECASE)
_JS_URI_RE = re.compile(r"\b(?:javascript|vbscript)\s*:", re.IGNORECASE)
_EVENT_HANDLER_RE = re.compile(r"\bon[a-z]+\s*=", re.IGNORECASE)


def reject_html_or_script(value: str | None) -> str | None:
    """Rejeita tags HTML, handlers inline ou scripts para mitigar XSS armazenado."""
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if (
        _HTML_TAG_RE.search(cleaned)
        or _SCRIPT_FRAGMENT_RE.search(cleaned)
        or _JS_URI_RE.search(cleaned)
        or _EVENT_HANDLER_RE.search(cleaned)
    ):
        raise ValueError("Tags HTML ou scripts não são permitidos.")
    return cleaned


def reject_html_or_script_required(value: str) -> str:
    """Versão obrigatória de validação anti-XSS."""
    result = reject_html_or_script(value)
    if not result:
        raise ValueError("Campo obrigatório não pode ser vazio.")
    return result


def normalize_phone(value: str) -> str:
    """Remove máscaras e valida telefone WhatsApp brasileiro com DDD (10 ou 11 dígitos)."""
    if not value:
        raise ValueError("Telefone/WhatsApp é obrigatório.")
    digits = re.sub(r"\D", "", value)
    if len(digits) not in (10, 11):
        raise ValueError("Telefone/WhatsApp deve conter 10 ou 11 dígitos numéricos com DDD.")
    return digits


def normalize_cpf_cnpj(value: str | None) -> str | None:
    """Remove máscaras de CPF/CNPJ opcional e valida 11 ou 14 dígitos."""
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        return None
    digits = re.sub(r"\D", "", stripped)
    if len(digits) not in (11, 14):
        raise ValueError("CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos.")
    return digits
