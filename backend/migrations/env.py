"""Runs the migrations. Alembic executes this file on every command."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection, pool
from sqlalchemy.ext.asyncio import create_async_engine

from mulejal.db.config import DatabaseSettings
from mulejal.db.models import Base

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)


def run_migrations(connection: Connection) -> None:
    # target_metadata: o que o Alembic compara com o banco no --autogenerate.
    context.configure(connection=connection, target_metadata=Base.metadata)
    # Uma transação só: se um passo falhar, o banco volta ao que era antes.
    with context.begin_transaction():
        context.run_migrations()


async def connect_and_run() -> None:
    # NullPool: a conexão fecha ao terminar, porque o comando roda e sai.
    engine = create_async_engine(DatabaseSettings().url, poolclass=pool.NullPool)
    async with engine.connect() as connection:
        # O Alembic é síncrono. O run_sync faz a ponte com a conexão async.
        await connection.run_sync(run_migrations)
    await engine.dispose()


if context.is_offline_mode():
    raise SystemExit("O modo offline (--sql) não é usado neste projeto.")

asyncio.run(connect_and_run())
