"""Schemas do painel resumido de indicadores operacionais (RF05)."""

from pydantic import BaseModel


class TempoMedioTriagemOut(BaseModel):
    minutos: float
    horas: float
    formatado: str
    amostra_demandas: int


class IndicadoresOut(BaseModel):
    mes_filtro: str | None = None
    total_demandas: int
    por_status: dict[str, int]
    por_categoria: dict[str, int]
    taxa_conclusao_percentual: float
    tempo_medio_triagem: TempoMedioTriagemOut
