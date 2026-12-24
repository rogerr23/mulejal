"""Database tables. Column meanings are documented in docs/modelo-de-dados.md."""

from datetime import datetime
from typing import Any, ClassVar
from uuid import UUID

from sqlalchemy import (
    CHAR,
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    MetaData,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    # Nomes previsíveis para as constraints: o downgrade precisa do nome para
    # apagar, e o erro do Postgres mostra qual regra foi quebrada.
    metadata = MetaData(
        naming_convention={
            "pk": "pk_%(table_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
        }
    )
    # Todo datetime vira TIMESTAMPTZ: data sempre com timezone.
    type_annotation_map: ClassVar = {datetime: DateTime(timezone=True)}


class Customer(Base):
    """Cliente do banco."""

    __tablename__ = "customers"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    # Identifica a pessoa sem guardar o CPF.
    cpf_hmac: Mapped[str] = mapped_column(CHAR(64), unique=True)
    # Só para exibir. Pode repetir entre clientes.
    cpf_masked: Mapped[str] = mapped_column(CHAR(14))


class Account(Base):
    """Conta de um cliente."""

    __tablename__ = "accounts"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    customer_id: Mapped[UUID] = mapped_column(ForeignKey("customers.id"))
    # Abertura da conta. Usada no sinal "conta nova".
    opened_at: Mapped[datetime]


class Transaction(Base):
    """Um Pix entre duas contas."""

    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount_cents > 0", name="amount_positive"),
        CheckConstraint(
            "payer_account_id <> payee_account_id", name="different_accounts"
        ),
        # Para montar a rede: os Pix de uma conta num período, em cada direção.
        Index(None, "payer_account_id", "occurred_at"),
        Index(None, "payee_account_id", "occurred_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    # Identificador único do Pix. O UNIQUE é a idempotência: o mesmo Pix não
    # entra duas vezes, mesmo que o Kafka entregue a mensagem de novo.
    end_to_end_id: Mapped[str] = mapped_column(CHAR(32), unique=True)
    # Quem paga.
    payer_account_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    # Quem recebe.
    payee_account_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    # Valor em centavos: R$ 150,00 = 15000.
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    # Quando o Pix aconteceu. É o horário que o detector usa.
    occurred_at: Mapped[datetime] = mapped_column(index=True)
    # Quando foi gravado aqui. O próprio Postgres preenche.
    ingested_at: Mapped[datetime] = mapped_column(server_default=func.now())


class DetectionRun(Base):
    """Uma execução do detector."""

    __tablename__ = "detection_runs"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    # Período analisado.
    period_start: Mapped[datetime]
    period_end: Mapped[datetime]
    # Pesos, limites e limiar usados nesta execução.
    params: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Alert(Base):
    """Conta que passou do limiar numa execução."""

    __tablename__ = "alerts"
    __table_args__ = (
        # No máximo um alerta por conta em cada execução.
        UniqueConstraint("run_id", "account_id"),
        CheckConstraint("score BETWEEN 0 AND 100", name="score_range"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("detection_runs.id"))
    account_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    score: Mapped[int] = mapped_column(SmallInteger)
    # Quais sinais dispararam e com que valor.
    signals: Mapped[dict[str, Any]] = mapped_column(JSONB)
    # Janela em que a conta teve o maior score.
    window_start: Mapped[datetime]
    window_end: Mapped[datetime]


class AlertAccount(Base):
    """Conta que faz parte da rede suspeita de um alerta."""

    __tablename__ = "alert_accounts"

    alert_id: Mapped[int] = mapped_column(ForeignKey("alerts.id"), primary_key=True)
    account_id: Mapped[UUID] = mapped_column(
        ForeignKey("accounts.id"), primary_key=True
    )


class GroundTruth(Base):
    """Gabarito: as contas que são laranja de verdade.

    Só a avaliação lê esta tabela. O detector e a API, nunca.
    """

    __tablename__ = "ground_truth"
    __table_args__ = (
        CheckConstraint("role IN ('collector', 'layer', 'cash_out')", name="role"),
    )

    account_id: Mapped[UUID] = mapped_column(
        ForeignKey("accounts.id"), primary_key=True
    )
    # Qual rede plantada pelo gerador.
    network_id: Mapped[int]
    # Papel na rede: recebe (collector), repassa (layer) ou saca (cash_out).
    role: Mapped[str] = mapped_column(Text)
