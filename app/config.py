"""Configurações da aplicação (lidas de variáveis de ambiente / .env)."""
import os
from functools import lru_cache
from urllib.parse import quote_plus

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv é opcional
    pass


def _build_database_url() -> str:
    """Monta a URL de conexão com o banco.

    Prioridade:
      1) DATABASE_URL explícito (use para SQLite ou casos avançados);
      2) Campos separados DB_USER/DB_PASSWORD/DB_HOST/DB_PORT/DB_NAME
         (a senha é codificada com segurança — caracteres como @ : / funcionam);
      3) SQLite local como padrão.
    """
    url = os.getenv("DATABASE_URL")
    if url:
        return url

    user = os.getenv("DB_USER")
    host = os.getenv("DB_HOST")
    if user and host:
        password = os.getenv("DB_PASSWORD", "")
        port = os.getenv("DB_PORT", "5432")
        name = os.getenv("DB_NAME", "scc_inventario")
        # quote_plus garante que @, :, /, espacos etc. na senha nao quebrem a URL
        return (
            f"postgresql+psycopg2://{quote_plus(user)}:{quote_plus(password)}"
            f"@{host}:{port}/{name}"
        )

    return "sqlite:///./inventario.db"


class Settings:
    DATABASE_URL: str = _build_database_url()
    APP_NAME: str = os.getenv("APP_NAME", "Inventário - Construção Civil")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"


@lru_cache
def get_settings() -> "Settings":
    return Settings()
