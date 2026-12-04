"""Esquemas Pydantic de entrada y salida de la API."""

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field, HttpUrl, field_validator

EstadoPublicacion = Literal["BORRADOR", "PUBLICADO"]


class Profile(BaseModel):
    nombre: str
    titulo: str
    formacion: str
    resumen: str
    ubicacion: str
    email: EmailStr
    enlaces: dict[str, HttpUrl]


class Skill(BaseModel):
    id: int
    nombre: str
    categoria: str
    nivel: str


class Project(BaseModel):
    id: int
    nombre: str
    descripcion: str
    tecnologias: list[str]
    estado: str


class BlogBlock(BaseModel):
    type: str
    tono: str | None = None
    titulo: str | None = None
    texto: str | None = None
    lenguaje: str | None = None
    codigo: str | None = None
    src: str | None = None
    alt: str | None = None
    pie: str | None = None


class BlogPost(BaseModel):
    slug: str
    titulo: str
    resumen: str
    categoria: str
    fecha: date
    lectura_minutos: int = Field(gt=0)
    tags: list[str]
    bloques: list[BlogBlock]
    estado: EstadoPublicacion = "PUBLICADO"


class BlogPostCreate(BaseModel):
    """Datos necesarios para publicar un artículo desde el CMS."""

    titulo: str = Field(min_length=3, max_length=160)
    slug: str = Field(min_length=1, max_length=160)
    categoria: str = Field(min_length=2, max_length=80)
    resumen: str = Field(min_length=10, max_length=300)
    lectura_minutos: int = Field(gt=0, le=240)
    estado: EstadoPublicacion = "PUBLICADO"
    bloques: list[BlogBlock] = Field(min_length=1)
    fecha: date | None = None
    tags: list[str] = Field(default_factory=list)

    @field_validator("titulo", "slug", "categoria", "resumen", mode="before")
    @classmethod
    def quitar_espacios(cls, valor: Any) -> Any:
        return valor.strip() if isinstance(valor, str) else valor


class BlogPostUpdate(BaseModel):
    """Actualización parcial de un artículo existente."""

    titulo: str | None = Field(default=None, min_length=3, max_length=160)
    slug: str | None = Field(default=None, min_length=1, max_length=160)
    categoria: str | None = Field(default=None, min_length=2, max_length=80)
    resumen: str | None = Field(default=None, min_length=10, max_length=300)
    lectura_minutos: int | None = Field(default=None, gt=0, le=240)
    estado: EstadoPublicacion | None = None
    bloques: list[BlogBlock] | None = Field(default=None, min_length=1)
    fecha: date | None = None
    tags: list[str] | None = None

    @field_validator("titulo", "slug", "categoria", "resumen", mode="before")
    @classmethod
    def quitar_espacios(cls, valor: Any) -> Any:
        return valor.strip() if isinstance(valor, str) else valor


class ContactoIn(BaseModel):
    """Datos que envía el cliente del formulario de contacto."""

    nombre: str = Field(min_length=2, max_length=80)
    email: EmailStr
    asunto: str = Field(min_length=3, max_length=120)
    mensaje: str = Field(min_length=10, max_length=2000)

    @field_validator("nombre", "asunto", "mensaje", mode="before")
    @classmethod
    def quitar_espacios(cls, valor: Any) -> Any:
        return valor.strip() if isinstance(valor, str) else valor


class ContactoOut(BaseModel):
    """Respuesta confirmando el registro del mensaje."""

    id: int
    nombre: str
    email: EmailStr
    asunto: str
    mensaje: str
    recibido_en: datetime
    idempotency_key: str | None = None


class DashboardResumen(BaseModel):
    """Resumen global del Dashboard."""

    visitas_totales: int
    visitantes_unicos: int
    retencion_promedio: float
    articulos_activos: int


class MetricasCategoria(BaseModel):
    categoria: str
    articulos: int
    visitas: int
    visitantes_unicos: int
    retencion_promedio: float


class MetricaSitio(BaseModel):
    sitio: str
    articulos: int
    visitas: int
    visitantes_unicos: int
    retencion_promedio: float


class ArticuloRanking(BaseModel):
    slug: str
    titulo: str
    categoria: str
    estado: EstadoPublicacion
    visitas: int
    visitantes_unicos: int
    retencion_promedio: float


class DashboardMetricsOut(BaseModel):
    """Métricas del Dashboard derivadas de los artículos actuales."""

    resumen: DashboardResumen
    por_categoria: list[MetricasCategoria]
    por_sitio: list[MetricaSitio]
    top_articulos: list[ArticuloRanking]
