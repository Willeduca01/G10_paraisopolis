"""Script idempotente de carga inicial (seed) para o MVP G10 Favelas."""

from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (
    CanalOrigem,
    CategoriaDemanda,
    Demanda,
    Empreendedor,
    HistoricoStatus,
    PerfilUsuario,
    StatusDemanda,
    Usuario,
)


def _get_or_create_usuario(
    db: Session,
    nome: str,
    email: str,
    senha: str,
    perfil: PerfilUsuario,
) -> Usuario:
    user = db.scalar(select(Usuario).where(Usuario.email == email))
    if user is None:
        user = Usuario(
            nome=nome,
            email=email,
            senha_hash=hash_password(senha),
            perfil=perfil.value,
            ativo=True,
        )
        db.add(user)
        db.flush()
    return user


def _get_or_create_empreendedor(
    db: Session,
    nome_completo: str,
    telefone_whatsapp: str,
    setor_atividade: str,
    nome_negocio: str | None = None,
    bairro_territorio: str = "Paraisópolis",
    documento_cpf_cnpj: str | None = None,
) -> Empreendedor:
    emp = db.scalar(
        select(Empreendedor).where(Empreendedor.telefone_whatsapp == telefone_whatsapp)
    )
    if emp is None:
        emp = Empreendedor(
            nome_completo=nome_completo,
            telefone_whatsapp=telefone_whatsapp,
            documento_cpf_cnpj=documento_cpf_cnpj,
            nome_negocio=nome_negocio,
            setor_atividade=setor_atividade,
            bairro_territorio=bairro_territorio,
        )
        db.add(emp)
        db.flush()
    return emp


def _ensure_demanda_with_history(
    db: Session,
    empreendedor: Empreendedor,
    responsavel: Usuario,
    categoria: CategoriaDemanda,
    descricao: str,
    canal_origem: CanalOrigem,
    aberto_em: datetime,
    transicoes: list[tuple[str | None, StatusDemanda, Usuario, str | None, datetime]],
) -> None:
    existing = db.scalar(
        select(Demanda).where(
            Demanda.id_empreendedor == empreendedor.id_empreendedor,
            Demanda.categoria == categoria.value,
            Demanda.descricao == descricao,
        )
    )
    if existing is not None:
        return

    final_status = transicoes[-1][1].value
    concluido_em = transicoes[-1][4] if final_status == StatusDemanda.CONCLUIDO.value else None

    demanda = Demanda(
        id_empreendedor=empreendedor.id_empreendedor,
        id_responsavel=responsavel.id_usuario,
        categoria=categoria.value,
        descricao=descricao,
        status_atual=final_status,
        canal_origem=canal_origem.value,
        aberto_em=aberto_em,
        concluido_em=concluido_em,
    )
    db.add(demanda)
    db.flush()

    for status_ant, status_novo, usuario_evento, obs, registrado_em in transicoes:
        hist = HistoricoStatus(
            id_demanda=demanda.id_demanda,
            id_usuario=usuario_evento.id_usuario,
            status_anterior=status_ant,
            status_novo=status_novo.value,
            observacao=obs,
            registrado_em=registrado_em,
        )
        db.add(hist)
    db.flush()


def seed_database(db: Session) -> None:
    """Popula usuários, empreendedores, demandas e histórico de forma idempotente."""
    carla = _get_or_create_usuario(
        db,
        nome="Carla Mendes",
        email="carla@g10favelas.org",
        senha="G10Senha2026",
        perfil=PerfilUsuario.ANALISTA,
    )
    lucas = _get_or_create_usuario(
        db,
        nome="Lucas Lima",
        email="lucas@g10favelas.org",
        senha="G10Admin2026",
        perfil=PerfilUsuario.COORDENADOR,
    )

    pedro = _get_or_create_empreendedor(
        db,
        nome_completo="Pedro Henrique Santos",
        telefone_whatsapp="11999990102",
        setor_atividade="Alimentação",
        nome_negocio="Sabores da Paraisópolis",
        bairro_territorio="Paraisópolis",
        documento_cpf_cnpj="12345678901",
    )
    joao = _get_or_create_empreendedor(
        db,
        nome_completo="João Silva",
        telefone_whatsapp="11999990103",
        setor_atividade="Serviços",
        nome_negocio="Barbearia do João",
        bairro_territorio="Paraisópolis",
    )
    maria = _get_or_create_empreendedor(
        db,
        nome_completo="Maria Oliveira",
        telefone_whatsapp="11999990104",
        setor_atividade="Moda e Vestuário",
        nome_negocio="Ateliê Maria Costura",
        bairro_territorio="Paraisópolis",
    )
    ana = _get_or_create_empreendedor(
        db,
        nome_completo="Ana Paula Costa",
        telefone_whatsapp="11999990105",
        setor_atividade="Beleza e Estética",
        nome_negocio="Beleza da Comunidade",
        bairro_territorio="Paraisópolis",
    )
    carlos = _get_or_create_empreendedor(
        db,
        nome_completo="Carlos Eduardo Souza",
        telefone_whatsapp="11999990106",
        setor_atividade="Tecnologia e Reparos",
        nome_negocio="Oficina Tech Paraisópolis",
        bairro_territorio="Paraisópolis",
    )
    fernanda = _get_or_create_empreendedor(
        db,
        nome_completo="Fernanda Lima",
        telefone_whatsapp="11999990107",
        setor_atividade="Alimentação",
        nome_negocio="Doces da Fê",
        bairro_territorio="Paraisópolis",
    )

    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=9, minute=0, second=0, microsecond=0)

    # 1. Pedro Henrique Santos - Capacitação em Gestão (Concluída por Lucas Lima)
    t_pedro_1 = month_start + timedelta(hours=1)
    _ensure_demanda_with_history(
        db,
        empreendedor=pedro,
        responsavel=lucas,
        categoria=CategoriaDemanda.CAPACITACAO,
        descricao="Capacitação em Gestão Financeira e precificação para marmitaria.",
        canal_origem=CanalOrigem.PRESENCIAL,
        aberto_em=t_pedro_1,
        transicoes=[
            (None, StatusDemanda.RECEBIDO, lucas, "Demanda registrada no balcão do G10.", t_pedro_1),
            (
                StatusDemanda.RECEBIDO.value,
                StatusDemanda.EM_ANALISE,
                lucas,
                "Avaliação de disponibilidade de turma noturna.",
                t_pedro_1 + timedelta(hours=1, minutes=30),
            ),
            (
                StatusDemanda.EM_ANALISE.value,
                StatusDemanda.ENCAMINHADO,
                lucas,
                "Encaminhado para turma de Gestão do G10 Bank / Escola.",
                t_pedro_1 + timedelta(hours=4, minutes=30),
            ),
            (
                StatusDemanda.ENCAMINHADO.value,
                StatusDemanda.CONCLUIDO,
                lucas,
                "Empreendedor concluiu os 4 módulos com certificado.",
                t_pedro_1 + timedelta(days=2),
            ),
        ],
    )

    # 2. Pedro Henrique Santos - Demanda recente de Microcrédito (Recebido por Carla Mendes)
    t_pedro_2 = now - timedelta(hours=2)
    if t_pedro_2 < month_start:
        t_pedro_2 = month_start + timedelta(hours=6)
    _ensure_demanda_with_history(
        db,
        empreendedor=pedro,
        responsavel=carla,
        categoria=CategoriaDemanda.MICROCREDITO,
        descricao="Solicitação de capital de giro para compra de freezer comercial.",
        canal_origem=CanalOrigem.WHATSAPP,
        aberto_em=t_pedro_2,
        transicoes=[
            (
                None,
                StatusDemanda.RECEBIDO,
                carla,
                "Pedido enviado via WhatsApp comunitário após conclusão da capacitação.",
                t_pedro_2,
            ),
        ],
    )

    # 3. João Silva - Microcrédito (Recebido)
    t_joao = month_start + timedelta(hours=8)
    _ensure_demanda_with_history(
        db,
        empreendedor=joao,
        responsavel=carla,
        categoria=CategoriaDemanda.MICROCREDITO,
        descricao="Linha de microcrédito produtivo para reforma de duas cadeiras de barbeiro.",
        canal_origem=CanalOrigem.PRESENCIAL,
        aberto_em=t_joao,
        transicoes=[
            (None, StatusDemanda.RECEBIDO, carla, "Aguardando conferência inicial.", t_joao),
        ],
    )

    # 4. Maria Oliveira - Capacitação (Em Análise)
    t_maria = month_start + timedelta(hours=10)
    _ensure_demanda_with_history(
        db,
        empreendedor=maria,
        responsavel=carla,
        categoria=CategoriaDemanda.CAPACITACAO,
        descricao="Curso de vendas digitais e fotografia de produtos para loja de costura.",
        canal_origem=CanalOrigem.INDICACAO,
        aberto_em=t_maria,
        transicoes=[
            (None, StatusDemanda.RECEBIDO, carla, "Indicada por associação de mulheres.", t_maria),
            (
                StatusDemanda.RECEBIDO.value,
                StatusDemanda.EM_ANALISE,
                carla,
                "Verificando agenda da próxima oficina de marketing.",
                t_maria + timedelta(hours=2),
            ),
        ],
    )

    # 5. Ana Paula Costa - Regularização (Encaminhado)
    t_ana = month_start + timedelta(hours=12)
    _ensure_demanda_with_history(
        db,
        empreendedor=ana,
        responsavel=lucas,
        categoria=CategoriaDemanda.REGULARIZACAO,
        descricao="Abertura de MEI e orientação sobre alvará simplificado para salão.",
        canal_origem=CanalOrigem.WHATSAPP,
        aberto_em=t_ana,
        transicoes=[
            (None, StatusDemanda.RECEBIDO, carla, "Contato inicial recebido via WhatsApp.", t_ana),
            (
                StatusDemanda.RECEBIDO.value,
                StatusDemanda.EM_ANALISE,
                carla,
                "Conferência de CNAE compatível.",
                t_ana + timedelta(hours=1),
            ),
            (
                StatusDemanda.EM_ANALISE.value,
                StatusDemanda.ENCAMINHADO,
                lucas,
                "Encaminhada ao mutirão de formalização MEI.",
                t_ana + timedelta(hours=3, minutes=30),
            ),
        ],
    )

    # 6. Carlos Eduardo Souza - Mentoria (Encaminhado)
    t_carlos = month_start + timedelta(hours=14)
    _ensure_demanda_with_history(
        db,
        empreendedor=carlos,
        responsavel=lucas,
        categoria=CategoriaDemanda.MENTORIA,
        descricao="Mentoria individual para controle de estoque de peças de celular.",
        canal_origem=CanalOrigem.PRESENCIAL,
        aberto_em=t_carlos,
        transicoes=[
            (None, StatusDemanda.RECEBIDO, lucas, "Atendimento presencial na sede.", t_carlos),
            (
                StatusDemanda.RECEBIDO.value,
                StatusDemanda.ENCAMINHADO,
                lucas,
                "Pareado com mentor voluntário de operações.",
                t_carlos + timedelta(hours=2),
            ),
        ],
    )

    # 7. Fernanda Lima - Mentoria (Concluído)
    t_fernanda = month_start + timedelta(hours=16)
    _ensure_demanda_with_history(
        db,
        empreendedor=fernanda,
        responsavel=carla,
        categoria=CategoriaDemanda.MENTORIA,
        descricao="Mentoria de precificação para encomendas de bolos e doces.",
        canal_origem=CanalOrigem.INDICACAO,
        aberto_em=t_fernanda,
        transicoes=[
            (None, StatusDemanda.RECEBIDO, carla, "Cadastro realizado.", t_fernanda),
            (
                StatusDemanda.RECEBIDO.value,
                StatusDemanda.ENCAMINHADO,
                carla,
                "Sessão agendada com mentora parceira.",
                t_fernanda + timedelta(hours=2),
            ),
            (
                StatusDemanda.ENCAMINHADO.value,
                StatusDemanda.CONCLUIDO,
                carla,
                "Planilha de custos entregue e validada com a empreendedora.",
                t_fernanda + timedelta(days=1),
            ),
        ],
    )

    db.commit()


def main() -> None:
    db = SessionLocal()
    try:
        seed_database(db)
        print("Seed G10 Favelas executado com sucesso.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
