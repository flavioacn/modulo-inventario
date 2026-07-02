"""Ponto de entrada da aplicação FastAPI (uso standalone)."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from inventario.config import get_settings
from inventario.database import Base, engine
from inventario.routers import api, web

settings = get_settings()

# Cria as tabelas (dev). Em produção use o schema.sql / migrações.
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, version="1.0.0",
              description="Módulo de inventário de insumos para construção civil.")

_STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount(f"{settings.MODULE_PREFIX}/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

app.include_router(web.router)  # páginas HTML
app.include_router(api.router)  # API JSON (prefixo "{MODULE_PREFIX}/api" já embutido no router)


@app.get("/health", tags=["infra"])
def health():
    return {"status": "ok", "app": settings.APP_NAME}
