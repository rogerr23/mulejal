"""create initial tables

Revision ID: 79b606dc3219
Revises:
Create Date: 2026-12-23 22:29:13.027599+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "79b606dc3219"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("cpf_hmac", sa.CHAR(length=64), nullable=False),
        sa.Column("cpf_masked", sa.CHAR(length=14), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_customers")),
        sa.UniqueConstraint("cpf_hmac", name=op.f("uq_customers_cpf_hmac")),
    )
    op.create_table(
        "detection_runs",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("params", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_detection_runs")),
    )
    op.create_table(
        "accounts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("customer_id", sa.Uuid(), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["customer_id"], ["customers.id"], name=op.f("fk_accounts_customer_id")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_accounts")),
    )
    op.create_table(
        "alerts",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("run_id", sa.BigInteger(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("score", sa.SmallInteger(), nullable=False),
        sa.Column("signals", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("window_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("window_end", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "score BETWEEN 0 AND 100", name=op.f("ck_alerts_score_range")
        ),
        sa.ForeignKeyConstraint(
            ["account_id"], ["accounts.id"], name=op.f("fk_alerts_account_id")
        ),
        sa.ForeignKeyConstraint(
            ["run_id"], ["detection_runs.id"], name=op.f("fk_alerts_run_id")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_alerts")),
        sa.UniqueConstraint(
            "run_id", "account_id", name=op.f("uq_alerts_run_id_account_id")
        ),
    )
    op.create_table(
        "ground_truth",
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("network_id", sa.Integer(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "role IN ('collector', 'layer', 'cash_out')",
            name=op.f("ck_ground_truth_role"),
        ),
        sa.ForeignKeyConstraint(
            ["account_id"], ["accounts.id"], name=op.f("fk_ground_truth_account_id")
        ),
        sa.PrimaryKeyConstraint("account_id", name=op.f("pk_ground_truth")),
    )
    op.create_table(
        "transactions",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("end_to_end_id", sa.CHAR(length=32), nullable=False),
        sa.Column("payer_account_id", sa.Uuid(), nullable=False),
        sa.Column("payee_account_id", sa.Uuid(), nullable=False),
        sa.Column("amount_cents", sa.BigInteger(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "ingested_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "amount_cents > 0", name=op.f("ck_transactions_amount_positive")
        ),
        sa.CheckConstraint(
            "payer_account_id <> payee_account_id",
            name=op.f("ck_transactions_different_accounts"),
        ),
        sa.ForeignKeyConstraint(
            ["payee_account_id"],
            ["accounts.id"],
            name=op.f("fk_transactions_payee_account_id"),
        ),
        sa.ForeignKeyConstraint(
            ["payer_account_id"],
            ["accounts.id"],
            name=op.f("fk_transactions_payer_account_id"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_transactions")),
        sa.UniqueConstraint(
            "end_to_end_id", name=op.f("uq_transactions_end_to_end_id")
        ),
    )
    op.create_index(
        op.f("ix_transactions_occurred_at"),
        "transactions",
        ["occurred_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_transactions_payee_account_id_occurred_at"),
        "transactions",
        ["payee_account_id", "occurred_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_transactions_payer_account_id_occurred_at"),
        "transactions",
        ["payer_account_id", "occurred_at"],
        unique=False,
    )
    op.create_table(
        "alert_accounts",
        sa.Column("alert_id", sa.BigInteger(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["account_id"], ["accounts.id"], name=op.f("fk_alert_accounts_account_id")
        ),
        sa.ForeignKeyConstraint(
            ["alert_id"], ["alerts.id"], name=op.f("fk_alert_accounts_alert_id")
        ),
        sa.PrimaryKeyConstraint(
            "alert_id", "account_id", name=op.f("pk_alert_accounts")
        ),
    )


def downgrade() -> None:
    op.drop_table("alert_accounts")
    op.drop_index(
        op.f("ix_transactions_payer_account_id_occurred_at"), table_name="transactions"
    )
    op.drop_index(
        op.f("ix_transactions_payee_account_id_occurred_at"), table_name="transactions"
    )
    op.drop_index(op.f("ix_transactions_occurred_at"), table_name="transactions")
    op.drop_table("transactions")
    op.drop_table("ground_truth")
    op.drop_table("alerts")
    op.drop_table("accounts")
    op.drop_table("detection_runs")
    op.drop_table("customers")
