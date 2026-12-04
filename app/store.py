"""Almacenamiento mutable en memoria para los artículos del CMS.

Los artículos semilla se copian de ``data.POSTS`` para que las pruebas y el
servidor puedan crear, editar y borrar sin alterar los datos originales.
"""

from copy import deepcopy

from .data import POSTS as POSTS_SEED

POSTS: list[dict] = deepcopy(POSTS_SEED)

CLAVES_IDEMPOTENCIA: dict[str, str] = {}


def reiniciar() -> None:
    """Restaurar el estado inicial (útil para pruebas locales)."""

    POSTS[:] = deepcopy(POSTS_SEED)
    CLAVES_IDEMPOTENCIA.clear()
