"""Ponto de entrada da aplicação FastAPI."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import Base, engine
from app.routers import api, web

settings = get_settings()

# Cria as tabelas (dev). Em produção use o schema.sql / migrações.
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, version="1.0.0",
              description="Módulo de inventário de insumos para construção civil.")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(web.router)               # páginas HTML
app.include_router(api.router, prefix="/api")  # API JSON


@app.get("/health", tags=["infra"])
def health():
    return {"status": "ok", "app": settings.APP_NAME}
