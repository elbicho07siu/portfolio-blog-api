"""Rutas del portafolio: perfil, habilidades y proyectos."""

from fastapi import APIRouter, Query

from ..data import PROFILE, PROJECTS, SKILLS
from ..schemas import Profile, Project, Skill

router = APIRouter(prefix="/api/v1", tags=["portfolio"])


@router.get("/profile", response_model=Profile, summary="Datos del perfil")
def obtener_profile() -> dict:
    return PROFILE


@router.get("/skills", response_model=list[Skill], summary="Habilidades tecnológicas")
def obtener_skills() -> list[dict]:
    return SKILLS


@router.get("/projects", response_model=list[Project], summary="Proyectos destacados")
def obtener_projects(
    tech: str | None = Query(
        default=None,
        description="Filtra los proyectos por tecnología (coincidencia parcial, sin distinción de mayúsculas).",
    ),
) -> list[dict]:
    if not tech:
        return PROJECTS

    buscado = tech.strip().casefold()
    if not buscado:
        return PROJECTS

    return [
        project
        for project in PROJECTS
        if any(buscado in tecnologia.casefold() for tecnologia in project["tecnologias"])
    ]
