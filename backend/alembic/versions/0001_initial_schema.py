"""Create the QR da Sala schema.

Revision ID: 0001_initial_schema
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "salas",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nome", sa.String(), nullable=False),
        sa.Column("bloco", sa.String(), nullable=True),
        sa.Column("descricao", sa.String(), nullable=True),
        sa.Column("qr_code", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("capacidade", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_salas_id", "salas", ["id"], unique=False)
    op.create_index("ix_salas_qr_code", "salas", ["qr_code"], unique=True)

    op.create_table(
        "agendamentos_sala",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sala_id", sa.Integer(), nullable=False),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=True),
        sa.Column("inicio", sa.DateTime(), nullable=False),
        sa.Column("fim", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["sala_id"], ["salas.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_agendamentos_sala_id", "agendamentos_sala", ["id"], unique=False)
    op.create_index(
        "ix_agendamentos_sala_sala_id",
        "agendamentos_sala",
        ["sala_id"],
        unique=False,
    )

    op.create_table(
        "chamados",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sala_id", sa.Integer(), nullable=False),
        sa.Column("categoria", sa.String(), nullable=False),
        sa.Column("responsavel", sa.String(), nullable=False),
        sa.Column("descricao", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["sala_id"], ["salas.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_chamados_id", "chamados", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_chamados_id", table_name="chamados")
    op.drop_table("chamados")
    op.drop_index("ix_agendamentos_sala_sala_id", table_name="agendamentos_sala")
    op.drop_index("ix_agendamentos_sala_id", table_name="agendamentos_sala")
    op.drop_table("agendamentos_sala")
    op.drop_index("ix_salas_qr_code", table_name="salas")
    op.drop_index("ix_salas_id", table_name="salas")
    op.drop_table("salas")
