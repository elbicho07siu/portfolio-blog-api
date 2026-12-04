"""Ruta de contacto con control de idempotencia en memoria."""

from datetime import datetime, timezone
from itertools import count

from fastapi import APIRouter, Header, HTTPException, status

from ..schemas import ContactoIn, ContactoOut

router = APIRouter(prefix="/api/v1", tags=["contact"])

_procesados: dict[str, ContactoOut] = {}
_secuencia = count(1)


@router.post(
    "/contact",
    response_model=ContactoOut,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un mensaje de contacto",
)
def registrar_contacto(
    payload: ContactoIn,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key",
        description="Clave opcional para evitar procesar dos veces el mismo mensaje.",
    ),
) -> ContactoOut:
    clave = idempotency_key.strip() if idempotency_key else None

    if clave:
        if len(clave) > 128:
            raise HTTPException(status_code=400, detail="Idempotency-Key demasiado larga")
        if clave in _procesados:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Esta Idempotency-Key ya fue procesada",
            )

    respuesta = ContactoOut(
        id=next(_secuencia),
        **payload.model_dump(),
        recibido_en=datetime.now(timezone.utc),
        idempotency_key=clave,
    )

    if clave:
        _procesados[clave] = respuesta

    return respuesta
