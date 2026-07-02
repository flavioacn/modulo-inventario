"""Configurações da aplicação (lidas de variáveis de ambiente / .env)."""
import os
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

try:
    from dotenv import dotenv_values
    # Carrega o .env deste módulo (caminho explícito, não depende de cwd) para
    # um dict LOCAL — NUNCA para os.environ (não usar load_dotenv aqui).
    # Motivo: quando este módulo roda embutido no hub sob "uvicorn --reload"
    # no Windows, o processo supervisor do --reload importa o app para
    # descobrir quais arquivos observar; se essa importação escrevesse em
    # os.environ, o worker filho (spawnado depois) herdaria esses valores e
    # o HUB acabaria enxergando o banco do MÓDULO por engano (bug real já
    # visto em produção local). Um dict local elimina esse vazamento.
    _env_file = dotenv_values(Path(__file__).resolve().parent.parent / ".env")
except ImportError:  # python-dotenv é opcional
    _env_file = {}


def _get(nome: str, padrao: str = None):
    """Prioridade: variável de ambiente real > .env deste módulo > padrão."""
    return os.environ.get(nome, _env_file.get(nome, padrao))


def _build_database_url() -> str:
    """Monta a URL de conexão com o banco.

    Prioridade:
      1) DATABASE_URL explícito (use para SQLite ou casos avançados);
      2) Campos separados DB_USER/DB_PASSWORD/DB_HOST/DB_PORT/DB_NAME
         (a senha é codificada com segurança — caracteres como @ : / funcionam);
      3) SQLite local como padrão.
    """
    url = _get("DATABASE_URL")
    if url:
        return url

    user = _get("DB_USER")
    host = _get("DB_HOST")
    if user and host:
        password = _get("DB_PASSWORD", "")
        port = _get("DB_PORT", "5432")
        name = _get("DB_NAME", "scc_inventario")
        # quote_plus garante que @, :, /, espacos etc. na senha nao quebrem a URL
        return (
            f"postgresql+psycopg2://{quote_plus(user)}:{quote_plus(password)}"
            f"@{host}:{port}/{name}"
        )

    return "sqlite:///./inventario.db"


class Settings:
    DATABASE_URL: str = _build_database_url()
    APP_NAME: str = _get("APP_NAME", "Inventário - Construção Civil")
    DEBUG: bool = _get("DEBUG", "true").lower() == "true"
    # Prefixo sob o qual as rotas deste módulo são montadas quando embutido em
    # outro processo (ex.: "/inventario" quando montado pelo hub scc-core).
    # Vazio ("") quando o módulo roda standalone. Esta continua vindo de
    # os.environ mesmo (ver hub/main.py) pois é setada explicitamente pelo
    # hub ANTES do import, não pelo .env deste módulo.
    MODULE_PREFIX: str = os.getenv("MODULE_PREFIX", "")


@lru_cache
def get_settings() -> "Settings":
    return Settings()
