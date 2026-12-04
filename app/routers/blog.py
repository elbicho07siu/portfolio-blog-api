"""Rutas del blog: listado, detalle y CRUD de artículos en memoria."""

from datetime import date

from fastapi import APIRouter, Header, HTTPException, Query, status

from ..schemas import BlogPost, BlogPostCreate, BlogPostUpdate
from ..store import CLAVES_IDEMPOTENCIA, POSTS

router = APIRouter(prefix="/api/v1/posts", tags=["blog"])


def _buscar_indice(slug: str) -> int | None:
    return next((i for i, post in enumerate(POSTS) if post["slug"] == slug), None)


@router.get("", response_model=list[BlogPost], summary="Listar artículos")
def listar_posts(
    category: str | None = Query(
        default=None,
        description="Filtra por categoría exacta, sin distinción de mayúsculas.",
    ),
) -> list[dict]:
    if not category:
        return POSTS

    buscado = category.strip().casefold()
    if not buscado:
        return POSTS

    return [post for post in POSTS if post["categoria"].casefold() == buscado]


@router.get("/{slug}", response_model=BlogPost, summary="Detalle de un artículo")
def obtener_post(slug: str) -> dict:
    indice = _buscar_indice(slug)
    if indice is None:
        raise HTTPException(status_code=404, detail=f"No existe el artículo con slug '{slug}'")

    return POSTS[indice]


@router.post(
    "",
    response_model=BlogPost,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un artículo",
)
def crear_post(
    payload: BlogPostCreate,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key",
        description="Clave opcional para evitar procesar dos veces la misma creación.",
    ),
) -> dict:
    clave = idempotency_key.strip() if idempotency_key else None

    if clave:
        if len(clave) > 128:
            raise HTTPException(status_code=400, detail="Idempotency-Key demasiado larga")
        if clave in CLAVES_IDEMPOTENCIA:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Esta Idempotency-Key ya fue procesada",
            )

    if _buscar_indice(payload.slug) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un artículo con el slug '{payload.slug}'",
        )

    articulo = payload.model_dump()
    articulo["fecha"] = articulo["fecha"] or date.today()
    articulo["tags"] = articulo["tags"] or []

    POSTS.append(articulo)
    if clave:
        CLAVES_IDEMPOTENCIA[clave] = articulo["slug"]

    return articulo


@router.put("/{slug}", response_model=BlogPost, summary="Actualizar un artículo")
def actualizar_post(slug: str, payload: BlogPostUpdate) -> dict:
    indice = _buscar_indice(slug)
    if indice is None:
        raise HTTPException(status_code=404, detail=f"No existe el artículo con slug '{slug}'")

    cambios = payload.model_dump(exclude_unset=True, exclude_none=True)
    nuevo_slug = cambios.get("slug", slug)

    if nuevo_slug != slug and _buscar_indice(nuevo_slug) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un artículo con el slug '{nuevo_slug}'",
        )

    POSTS[indice] = {**POSTS[indice], **cambios}
    return POSTS[indice]


@router.delete("/{slug}", summary="Eliminar un artículo")
def eliminar_post(slug: str) -> dict[str, str]:
    indice = _buscar_indice(slug)
    if indice is None:
        raise HTTPException(status_code=404, detail=f"No existe el artículo con slug '{slug}'")

    del POSTS[indice]
    return {"mensaje": "Artículo eliminado correctamente", "slug": slug}
