"""Enumerações de domínio compartilhadas entre ORM, Pydantic e serviços."""

from enum import Enum


class PerfilUsuario(str, Enum):
    ANALISTA = "analista"
    COORDENADOR = "coordenador"


class CategoriaDemanda(str, Enum):
    CAPACITACAO = "capacitacao"
    MICROCREDITO = "microcredito"
    MENTORIA = "mentoria"
    REGULARIZACAO = "regularizacao"


class StatusDemanda(str, Enum):
    RECEBIDO = "recebido"
    EM_ANALISE = "em_analise"
    ENCAMINHADO = "encaminhado"
    CONCLUIDO = "concluido"


class CanalOrigem(str, Enum):
    PRESENCIAL = "presencial"
    WHATSAPP = "whatsapp"
    INDICACAO = "indicacao"
