"""Punto de entrada de la API REST del portafolio y blog."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import blog, cms, contact, portfolio

load_dotenv()

ORIGENES_PERMITIDOS = [
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:5174",
    "http://localhost:5174",
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "https://elbicho07siu.github.io",
]

app = FastAPI(
    title="Portfolio & Blog API",
    description="API REST para el portafolio y blog de Jahaziel Valencia Díaz.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES_PERMITIDOS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Idempotency-Key"],
)

app.include_router(portfolio.router)
app.include_router(blog.router)
app.include_router(cms.router)
app.include_router(contact.router)


@app.get("/health", tags=["health"], summary="Estado del servicio")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "app": os.getenv("APP_NAME", "Portfolio & Blog API"),
        "environment": os.getenv("ENVIRONMENT", "development"),
    }
