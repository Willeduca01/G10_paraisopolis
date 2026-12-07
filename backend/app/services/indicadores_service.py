"""Serviço de indicadores operacionais (RF05)."""

from datetime import datetime, timezone
import re
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError
from app.core.security import ensure_utc
from app.models.enums import CategoriaDemanda, StatusDemanda
from app.repositories.demanda_repository import demanda_repository
from app.schemas.indicadores import IndicadoresOut, TempoMedioTriagemOut

_MES_RE = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")


def _parse_mes_range(mes: str | None) -> tuple[datetime | None, datetime | None]:
    if not mes:
        return None, None
    match = _MES_RE.match(mes.strip())
    if not match:
        raise BadRequestError("Parâmetro 'mes' deve seguir o formato YYYY-MM.")
    year = int(match.group(1))
    month = int(match.group(2))
    start_dt = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        end_dt = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end_dt = datetime(year, month + 1, 1, tzinfo=timezone.utc)
    return start_dt, end_dt


def _format_minutes(minutes: float) -> str:
    total_mins = round(minutes)
    hours, rem_mins = divmod(total_mins, 60)
    if hours > 0 and rem_mins > 0:
        return f"{hours}h {rem_mins}min"
    if hours > 0:
        return f"{hours}h"
    return f"{rem_mins}min"


class IndicadoresService:
    def get_indicadores(self, db: Session, mes: str | None = None) -> IndicadoresOut:
        start_dt, end_dt = _parse_mes_range(mes)
        demandas = demanda_repository.list_for_indicadores(db, start_dt=start_dt, end_dt=end_dt)

        por_status = {status.value: 0 for status in StatusDemanda}
        por_categoria = {cat.value: 0 for cat in CategoriaDemanda}
        triage_durations_minutes: list[float] = []

        for demanda in demandas:
            if demanda.status_atual in por_status:
                por_status[demanda.status_atual] += 1
            if demanda.categoria in por_categoria:
                por_categoria[demanda.categoria] += 1

            recebido_times = [
                ensure_utc(h.registrado_em)
                for h in demanda.historico
                if h.status_novo == StatusDemanda.RECEBIDO.value
            ]
            encaminhado_times = [
                ensure_utc(h.registrado_em)
                for h in demanda.historico
                if h.status_novo == StatusDemanda.ENCAMINHADO.value
            ]
            if recebido_times and encaminhado_times:
                first_recebido = min(recebido_times)
                first_encaminhado = min(encaminhado_times)
                diff_seconds = (first_encaminhado - first_recebido).total_seconds()
                if diff_seconds >= 0:
                    triage_durations_minutes.append(diff_seconds / 60.0)

        total_demandas = len(demandas)
        concluidas = por_status[StatusDemanda.CONCLUIDO.value]
        taxa_conclusao = (
            round((concluidas / total_demandas) * 100.0, 2) if total_demandas > 0 else 0.0
        )

        amostra = len(triage_durations_minutes)
        if amostra > 0:
            avg_minutes = round(sum(triage_durations_minutes) / amostra, 2)
            avg_hours = round(avg_minutes / 60.0, 2)
            formatado = _format_minutes(avg_minutes)
        else:
            avg_minutes = 0.0
            avg_hours = 0.0
            formatado = "0min"

        return IndicadoresOut(
            mes_filtro=mes,
            total_demandas=total_demandas,
            por_status=por_status,
            por_categoria=por_categoria,
            taxa_conclusao_percentual=taxa_conclusao,
            tempo_medio_triagem=TempoMedioTriagemOut(
                minutos=avg_minutes,
                horas=avg_hours,
                formatado=formatado,
                amostra_demandas=amostra,
            ),
        )


indicadores_service = IndicadoresService()
