"""Database settings, read from the environment or from the .env file."""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# O .env fica na raiz do repositório, cinco níveis acima deste arquivo.
ENV_FILE = Path(__file__).resolve().parents[4] / ".env"


class DatabaseSettings(BaseSettings):
    """Cada campo vem da variável de mesmo nome (postgres_user = POSTGRES_USER).

    Uma variável de ambiente ganha do .env. Campo sem valor padrão é obrigatório.
    """

    # extra="ignore": o .env tem outras variáveis, como a CPF_HMAC_KEY.
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    postgres_user: str
    # SecretStr aparece como "**********" se for impresso ou for parar num log.
    postgres_password: SecretStr
    postgres_db: str
    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5432

    @property
    def url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )
