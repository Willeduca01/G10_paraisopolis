"""Esquema inicial G10 Favelas: usuarios, empreendedores, demandas e historico_status.

Revision ID: 20260401_0001
Revises:
Create Date: 2026-04-01 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260401_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "usuarios",
        sa.Column("id_usuario", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("nome", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("senha_hash", sa.String(length=255), nullable=False),
        sa.Column("perfil", sa.String(length=20), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("perfil IN ('analista', 'coordenador')", name="ck_usuarios_perfil"),
        sa.PrimaryKeyConstraint("id_usuario"),
        sa.UniqueConstraint("email", name="uq_usuarios_email"),
    )
    op.create_index("ix_usuarios_email", "usuarios", ["email"], unique=True)

    op.create_table(
        "empreendedores",
        sa.Column("id_empreendedor", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("nome_completo", sa.String(length=180), nullable=False),
        sa.Column("telefone_whatsapp", sa.String(length=20), nullable=False),
        sa.Column("documento_cpf_cnpj", sa.String(length=14), nullable=True),
        sa.Column("nome_negocio", sa.String(length=180), nullable=True),
        sa.Column("setor_atividade", sa.String(length=120), nullable=False),
        sa.Column("bairro_territorio", sa.String(length=120), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id_empreendedor"),
        sa.UniqueConstraint("documento_cpf_cnpj", name="uq_empreendedores_documento_cpf_cnpj"),
        sa.UniqueConstraint("telefone_whatsapp", name="uq_empreendedores_telefone_whatsapp"),
    )
    op.create_index(
        "ix_empreendedores_telefone_whatsapp",
        "empreendedores",
        ["telefone_whatsapp"],
        unique=True,
    )

    op.create_table(
        "demandas",
        sa.Column("id_demanda", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("id_empreendedor", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("id_responsavel", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("categoria", sa.String(length=30), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("status_atual", sa.String(length=20), nullable=False),
        sa.Column("canal_origem", sa.String(length=20), nullable=False),
        sa.Column("aberto_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("concluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "categoria IN ('capacitacao', 'microcredito', 'mentoria', 'regularizacao')",
            name="ck_demandas_categoria",
        ),
        sa.CheckConstraint(
            "status_atual IN ('recebido', 'em_analise', 'encaminhado', 'concluido')",
            name="ck_demandas_status_atual",
        ),
        sa.CheckConstraint(
            "canal_origem IN ('presencial', 'whatsapp', 'indicacao')",
            name="ck_demandas_canal_origem",
        ),
        sa.ForeignKeyConstraint(
            ["id_empreendedor"],
            ["empreendedores.id_empreendedor"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["id_responsavel"],
            ["usuarios.id_usuario"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id_demanda"),
    )
    op.create_index("ix_demandas_id_empreendedor", "demandas", ["id_empreendedor"], unique=False)
    op.create_index("ix_demandas_status_atual", "demandas", ["status_atual"], unique=False)

    op.create_table(
        "historico_status",
        sa.Column("id_historico", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("id_demanda", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("id_usuario", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("status_anterior", sa.String(length=20), nullable=True),
        sa.Column("status_novo", sa.String(length=20), nullable=False),
        sa.Column("observacao", sa.Text(), nullable=True),
        sa.Column("registrado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status_anterior IS NULL OR status_anterior IN ('recebido', 'em_analise', 'encaminhado', 'concluido')",
            name="ck_historico_status_anterior",
        ),
        sa.CheckConstraint(
            "status_novo IN ('recebido', 'em_analise', 'encaminhado', 'concluido')",
            name="ck_historico_status_novo",
        ),
        sa.ForeignKeyConstraint(
            ["id_demanda"],
            ["demandas.id_demanda"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["id_usuario"],
            ["usuarios.id_usuario"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id_historico"),
    )
    op.create_index(
        "ix_historico_status_id_demanda",
        "historico_status",
        ["id_demanda"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_historico_status_id_demanda", table_name="historico_status")
    op.drop_table("historico_status")
    op.drop_index("ix_demandas_status_atual", table_name="demandas")
    op.drop_index("ix_demandas_id_empreendedor", table_name="demandas")
    op.drop_table("demandas")
    op.drop_index("ix_empreendedores_telefone_whatsapp", table_name="empreendedores")
    op.drop_table("empreendedores")
    op.drop_index("ix_usuarios_email", table_name="usuarios")
    op.drop_table("usuarios")
