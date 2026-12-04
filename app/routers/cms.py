"""Métricas del Dashboard calculadas desde el estado actual del CMS.

No hay un servicio de analítica externo: las cifras se derivan de forma
determinista de cada artículo (slug y tiempo de lectura), de modo que cambian
cuando se crea, edita o elimina contenido en el Blog Dev o en el portafolio.
"""

from fastapi import APIRouter

from ..schemas import (
    ArticuloRanking,
    DashboardMetricsOut,
    DashboardResumen,
    MetricaSitio,
    MetricasCategoria,
)
from ..store import POSTS

router = APIRouter(prefix="/api/v1/cms", tags=["cms"])

SITIO_POR_CATEGORIA = {"Dev & Proyectos": "Portafolio"}
SITIOS = ("Blog Dev", "Portafolio")
TOP_ARTICULOS = 5


def _metricas_articulo(post: dict) -> tuple[int, int, float]:
    """Visitas, visitantes únicos y retención estimados para un artículo."""

    semilla = sum((index + 1) * ord(caracter) for index, caracter in enumerate(post["slug"]))
    lectura = int(post["lectura_minutos"])
    visitas = 120 + semilla % 380 + lectura * 12
    visitantes = max(1, round(visitas * (0.55 + (semilla % 30) / 100)))
    retencion = round(min(98.0, 58 + (semilla % 35) + min(lectura, 10)), 1)
    return visitas, visitantes, retencion


def _retencion_promedio(filas: list[tuple[int, int, float]]) -> float:
    visitas = sum(visita for visita, _, _ in filas)
    if not visitas:
        return 0.0
    return round(sum(retencion * visita for visita, _, retencion in filas) / visitas, 1)


def _resumen_grupo(filas: list[tuple[int, int, float]]) -> dict[str, int | float]:
    return {
        "articulos": len(filas),
        "visitas": sum(visita for visita, _, _ in filas),
        "visitantes_unicos": sum(visitantes for _, visitantes, _ in filas),
        "retencion_promedio": _retencion_promedio(filas),
    }


@router.get("/metrics", response_model=DashboardMetricsOut, summary="Métricas del Dashboard")
def obtener_metricas() -> DashboardMetricsOut:
    filas = [
        (post, *_metricas_articulo(post))
        for post in POSTS
    ]

    globales = _resumen_grupo([(visitas, visitantes, retencion) for _, visitas, visitantes, retencion in filas])

    por_categoria: dict[str, list[tuple[int, int, float]]] = {}
    por_sitio: dict[str, list[tuple[int, int, float]]] = {sitio: [] for sitio in SITIOS}

    for post, visitas, visitantes, retencion in filas:
        categoria = post["categoria"]
        sitio = SITIO_POR_CATEGORIA.get(categoria, "Blog Dev")
        por_categoria.setdefault(categoria, []).append((visitas, visitantes, retencion))
        por_sitio[sitio].append((visitas, visitantes, retencion))

    resumen = DashboardResumen(
        visitas_totales=int(globales["visitas"]),
        visitantes_unicos=int(globales["visitantes_unicos"]),
        retencion_promedio=float(globales["retencion_promedio"]),
        articulos_activos=sum(
            1 for post, _, _, _ in filas if post.get("estado", "PUBLICADO") == "PUBLICADO"
        ),
    )

    categorias = [
        MetricasCategoria(categoria=categoria, **_resumen_grupo(grupo))
        for categoria, grupo in por_categoria.items()
    ]
    categorias.sort(key=lambda metrica: metrica.visitas, reverse=True)

    sitios = [
        MetricaSitio(sitio=sitio, **_resumen_grupo(grupo))
        for sitio, grupo in por_sitio.items()
    ]

    mejores = sorted(filas, key=lambda fila: fila[1], reverse=True)[:TOP_ARTICULOS]
    ranking = [
        ArticuloRanking(
            slug=post["slug"],
            titulo=post["titulo"],
            categoria=post["categoria"],
            estado=post.get("estado", "PUBLICADO"),
            visitas=visitas,
            visitantes_unicos=visitantes,
            retencion_promedio=retencion,
        )
        for post, visitas, visitantes, retencion in mejores
    ]

    return DashboardMetricsOut(
        resumen=resumen,
        por_categoria=categorias,
        por_sitio=sitios,
        top_articulos=ranking,
    )
