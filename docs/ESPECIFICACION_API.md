# Especificación Arquitectónica de la API

**Servicio:** `portfolio-blog-api`  
**Versión del servicio:** 1.0.0  
**Autor:** Jahaziel Valencia Díaz  
**Repositorio:** https://github.com/elbicho07siu/portfolio-blog-api  
**Documento:** `docs/ESPECIFICACION_API.md`  
**Fecha:** 3 de diciembre de 2026  
**Estado:** Vigente para la entrega académica

---

## PASO 1 DE 6: Contexto y Objetivo General

### 1.1 Servicio

`portfolio-blog-api` es una API REST construida con **FastAPI** y **Pydantic** que centraliza el contenido del portafolio personal de Jahaziel Valencia Díaz y del blog asociado. El servicio se ejecuta con **Uvicorn** y carga configuración local mediante **python-dotenv**.

La API es la fuente de verdad para el perfil profesional, las habilidades, los proyectos, los artículos del blog, los mensajes de contacto y las métricas del Dashboard del CMS. Los consumidores no mantienen copias propias del contenido: lo solicitan a la API y lo presentan en sus respectivas interfaces.

### 1.2 Objetivo general

Proveer una interfaz HTTP única, validada y documentada para que el **Portafolio**, **Blog Dev** y **JV CMS Studio** consulten y administren el contenido personal y editorial, evitando duplicar datos entre aplicaciones y manteniendo un contrato estable bajo el prefijo `/api/v1`.

Objetivos específicos:

- Entregar el perfil, las habilidades y los proyectos del portafolio mediante endpoints de solo lectura.
- Permitir que Blog Dev consulte artículos publicados y borradores.
- Permitir que JV CMS Studio cree, edite y elimine artículos, y consulte las métricas del Dashboard.
- Validar la entrada con Pydantic antes de ejecutar la lógica de negocio.
- Exponer documentación interactiva automática en `/docs` y `/redoc`.
- Mantener una convención de errores y códigos HTTP consistente.

### 1.3 Consumidores

| Consumidor | Rol | Uso principal de la API |
| --- | --- | --- |
| **Landing Page** | Sitio público de presentación profesional | Consulta perfil, habilidades y proyectos; envía mensajes mediante el formulario de contacto. |
| **Blog Dev** | Sitio público de artículos | Consulta el listado y el detalle de artículos para renderizar el blog. |
| **JV CMS Studio** | Aplicación editorial interna | Crea, actualiza y elimina artículos; consulta el Dashboard de métricas y el contenido base. |

### 1.4 Alcance actual

- Perfil único del autor y enlaces profesionales.
- Catálogo de habilidades tecnológicas agrupadas por categoría.
- Catálogo de proyectos destacados filtrable por tecnología.
- Listado y detalle de artículos del blog.
- CRUD de artículos con validación de slug e idempotencia.
- Registro de mensajes de contacto con idempotencia.
- Métricas derivadas del estado actual de los artículos.
- CORS habilitado para los orígenes locales de desarrollo y GitHub Pages.

### 1.5 Límites actuales

| Límite | Descripción |
| --- | --- |
| **Persistencia en memoria** | Los artículos y las claves de idempotencia viven en memoria. Al reiniciar el proceso se restauran los datos semilla y se pierden los cambios. |
| **Sin base de datos externa** | No existe integración con MariaDB, PostgreSQL u otro motor; el almacenamiento es un diccionario/lista en Python. |
| **Sin autenticación** | Todos los endpoints son públicos. No hay login, tokens, roles ni protección de escritura. |
| **Sin autorización por recurso** | Cualquier cliente puede crear, editar o eliminar artículos si conoce la ruta. |
| **Contacto sin entrega real** | El mensaje se registra en memoria y se confirma con un identificador; no se envía correo ni se persiste en una base. |
| **Métricas simuladas** | Las cifras se calculan de forma determinista a partir del slug y del tiempo de lectura; no provienen de analítica real. |
| **Sin paginación** | Los listados devuelven todos los elementos disponibles. |
| **Sin rate limiting** | No hay límite de solicitudes ni protección anti-spam. |
| **Sin auditoría** | No se registran autores, fechas de modificación ni historial de cambios. |
| **CORS acotado** | Los orígenes están definidos en `app/main.py`; no se leen dinámicamente desde una variable de entorno. |
| **Idempotencia por proceso** | Las claves se guardan en memoria y no se comparten entre instancias o reinicios. |
| **Slug sin regex estricta** | Se valida longitud y unicidad, pero no se impone un patrón kebab-case; la convención se recomienda, no se fuerza. |

## PASO 2 DE 6: Glosario de Sustantivos del Dominio

| Entidad | Definición | Identificador |
| --- | --- | --- |
| **Profile** | Conjunto único de datos profesionales del autor: nombre, título, formación, resumen, ubicación, correo y enlaces. Es un recurso singleton de solo lectura. | `PROFILE` en `app/data.py`; recurso `/api/v1/profile` (sin id numérico). |
| **Skill** | Habilidad tecnológica declarada por el autor, clasificada por categoría y nivel de dominio. | `id` entero único dentro del catálogo; ejemplo: `1` para Java. |
| **Project** | Proyecto destacado del portafolio con descripción, tecnologías y estado de avance. | `id` entero único dentro del catálogo; ejemplo: `1` para BakingDesk. |
| **BlogPost** | Artículo editorial del blog. Contiene metadatos de publicación, estado, etiquetas y una secuencia de bloques de contenido. | `slug` textual único; ejemplo: `hola-mundo-build-in-public-upchiapas`. |
| **BlogBlock** | Unidad de contenido dentro de un artículo: párrafo, callout o bloque de código. No tiene identidad independiente. | Índice posicional dentro de `BlogPost.bloques[]`; ejemplo: `bloques[0]`. |
| **ContactMessage** | Mensaje enviado desde el formulario de contacto, con datos del remitente y confirmación de recepción. En el código se representa con `ContactoIn` y `ContactoOut`. | `id` entero generado por el servidor; opcionalmente `idempotency_key`. |
| **DashboardMetrics** | Conjunto agregado de métricas del CMS: resumen global, métricas por categoría, por sitio y ranking de artículos. En el código se representa con `DashboardMetricsOut`. | Recurso singleton `/api/v1/cms/metrics`; no tiene id propio. |

**Nota de nomenclatura:** el dominio funcional usa los nombres en inglés de este glosario; la implementación conserva nombres en español para varios campos (`nombre`, `titulo`, `categoria`, `fecha`, `bloques`) y para los esquemas `ContactoIn`/`ContactoOut`. El contrato HTTP expuesto es el que aparece en el Paso 5.

## PASO 3 DE 6: Modelado de Datos e Invariantes

### 3.1 Simbología

| Símbolo | Significado |
| --- | --- |
| `!` | Atributo obligatorio en el contrato correspondiente. |
| `?` | Atributo opcional; puede omitirse o ser `null` según el esquema. |
| `#` | Atributo de solo lectura: lo genera o calcula el servidor. |
| `@` | Atributo inmutable después de su creación. |

Un atributo puede combinar símbolos; por ejemplo, `! # @` significa obligatorio, de solo lectura e inmutable.

### 3.2 Entidades de catálogo y perfil

| Entidad | Atributo | Símbolo | Regla |
| --- | --- | --- | --- |
| **Profile** | `nombre` | `! #` | Cadena con el nombre completo. |
| **Profile** | `titulo` | `! #` | Cadena descriptiva del rol o puesto actual. |
| **Profile** | `formacion` | `! #` | Cadena con la formación académica. |
| **Profile** | `resumen` | `! #` | Texto libre de presentación profesional. |
| **Profile** | `ubicacion` | `! #` | Cadena con ciudad y estado. |
| **Profile** | `email` | `! #` | Correo válido validado con `EmailStr`. |
| **Profile** | `enlaces` | `! #` | Diccionario de URLs absolutas; claves como `github`, `instagram`, `blog`. |
| **Skill** | `id` | `! # @` | Entero único; generado en los datos semilla. |
| **Skill** | `nombre` | `! #` | Nombre de la tecnología. |
| **Skill** | `categoria` | `! #` | Agrupación: Lenguajes, Datos, Web, Herramientas, Sistemas o Infraestructura. |
| **Skill** | `nivel` | `! #` | Nivel declarado: Intermedio o En práctica en los datos actuales. |
| **Project** | `id` | `! # @` | Entero único; generado en los datos semilla. |
| **Project** | `nombre` | `! #` | Nombre del proyecto. |
| **Project** | `descripcion` | `! #` | Texto descriptivo del proyecto. |
| **Project** | `tecnologias` | `! #` | Lista de cadenas; puede usarse para el filtro `?tech=` en la API. |
| **Project** | `estado` | `! #` | Estado libre: Desplegada, Completa o En desarrollo en los datos actuales. |

### 3.3 BlogPost y BlogBlock

| Entidad | Atributo | Símbolo | Regla |
| --- | --- | --- | --- |
| **BlogPost** | `slug` | `!` | Identificador lógico único; 1–160 caracteres; puede cambiar mediante `PUT` si no colisiona. |
| **BlogPost** | `titulo` | `!` | 3–160 caracteres; se recorta antes de validar. |
| **BlogPost** | `resumen` | `!` | 10–300 caracteres; se recorta antes de validar. |
| **BlogPost** | `categoria` | `!` | 2–80 caracteres; se recorta antes de validar. |
| **BlogPost** | `fecha` | `!` | Fecha ISO `YYYY-MM-DD`; si se omite al crear, el servidor usa la fecha actual. |
| **BlogPost** | `lectura_minutos` | `!` | Entero mayor que 0 y menor o igual a 240. |
| **BlogPost** | `tags` | `!` | Lista de cadenas; por defecto `[]` al crear. |
| **BlogPost** | `bloques` | `!` | Lista con al menos un `BlogBlock`. |
| **BlogPost** | `estado` | `!` | Enum `BORRADOR` o `PUBLICADO`; por defecto `PUBLICADO`. |
| **BlogBlock** | `type` | `!` | Tipo de bloque; en los datos actuales: `paragraph`, `callout` o `code`. |
| **BlogBlock** | `tono` | `?` | Tono del callout; en los datos actuales: `info`, `tip` o `warning`. |
| **BlogBlock** | `titulo` | `?` | Título opcional del bloque. |
| **BlogBlock** | `texto` | `?` | Texto del párrafo o del callout. |
| **BlogBlock** | `lenguaje` | `?` | Lenguaje del bloque de código; ejemplo: `python`. |
| **BlogBlock** | `codigo` | `?` | Código fuente como texto. |
| **BlogBlock** | `src` | `?` | URL de recurso, si el bloque lo requiere. |
| **BlogBlock** | `alt` | `?` | Texto alternativo del recurso. |
| **BlogBlock** | `pie` | `?` | Pie o leyenda del recurso. |

### 3.4 ContactMessage y DashboardMetrics

| Entidad | Atributo | Símbolo | Regla |
| --- | --- | --- | --- |
| **ContactMessage** | `id` | `! # @` | Entero secuencial generado por el servidor. |
| **ContactMessage** | `nombre` | `!` | 2–80 caracteres; se recorta antes de validar. |
| **ContactMessage** | `email` | `!` | Correo válido validado con `EmailStr`. |
| **ContactMessage** | `asunto` | `!` | 3–120 caracteres; se recorta antes de validar. |
| **ContactMessage** | `mensaje` | `!` | 10–2000 caracteres; se recorta antes de validar. |
| **ContactMessage** | `recibido_en` | `! # @` | Fecha y hora UTC generada por el servidor. |
| **ContactMessage** | `idempotency_key` | `? #` | Clave opcional recibida en la cabecera; se devuelve en la respuesta. |
| **DashboardMetrics** | `resumen` | `! #` | Objeto agregado global calculado desde los artículos actuales. |
| **DashboardMetrics** | `por_categoria` | `! #` | Lista de métricas agregadas por categoría, ordenada por visitas descendentes. |
| **DashboardMetrics** | `por_sitio` | `! #` | Lista de métricas para Blog Dev y Portafolio. |
| **DashboardMetrics** | `top_articulos` | `! #` | Hasta 5 artículos ordenados por visitas descendentes. |

### 3.5 Invariantes y reglas de negocio

| Código | Invariante | Implementación actual |
| --- | --- | --- |
| **I-01** | El `slug` de un `BlogPost` es único en todo el catálogo. | `POST` devuelve `409` si ya existe; `PUT` devuelve `409` si el nuevo slug colisiona. |
| **I-02** | Un `BlogPost` siempre tiene un `slug` no vacío y de máximo 160 caracteres. | Validación Pydantic `min_length=1`, `max_length=160`. |
| **I-03** | Los `POST` de artículos aceptan una `Idempotency-Key` opcional y única. | La clave se recorta, se limita a 128 caracteres y se guarda en `CLAVES_IDEMPOTENCIA`; una clave repetida devuelve `409`. |
| **I-04** | Los `POST` de contacto aceptan una `Idempotency-Key` opcional y única. | Se guarda en `_procesados`; una clave repetida devuelve `409`. |
| **I-05** | Las claves de idempotencia de artículos y de contacto son independientes. | Cada flujo mantiene su propio diccionario en memoria. |
| **I-06** | El estado de un artículo solo puede ser `BORRADOR` o `PUBLICADO`. | Enum `EstadoPublicacion` en Pydantic; valor por defecto `PUBLICADO`. |
| **I-07** | Las métricas de “artículos activos” solo cuentan artículos `PUBLICADO`. | `cms.py` filtra por `estado == "PUBLICADO"` para el resumen. |
| **I-08** | Los campos obligatorios deben respetar sus longitudes mínimas y máximas. | Validaciones `Field` de Pydantic; una violación produce `422`. |
| **I-09** | `lectura_minutos` debe ser mayor que 0 y menor o igual a 240. | `Field(gt=0, le=240)`. |
| **I-10** | Un artículo debe contener al menos un bloque al crearse o actualizarse. | `Field(min_length=1)` en `bloques`. |
| **I-11** | Si no se envía `fecha` al crear, se asigna la fecha actual. | `articulo["fecha"] = articulo["fecha"] or date.today()`. |
| **I-12** | Si no se envían `tags`, se asigna una lista vacía. | `articulo["tags"] = articulo["tags"] or []`. |
| **I-13** | Los campos generados por el servidor no se aceptan desde el cliente. | `ContactoOut` agrega `id` y `recibido_en`; `BlogPostCreate` no recibe campos internos. |
| **I-14** | Los cambios se pierden al reiniciar el proceso. | `store.py` usa `deepcopy` de los datos semilla y diccionarios en memoria. |
| **I-15** | El contacto no se persiste ni se envía por correo. | Solo se construye y devuelve `ContactoOut`; no hay integración SMTP. |
| **I-16** | Los filtros `tech` y `category` no distinguen mayúsculas y aceptan cadenas vacías. | `casefold()` y retorno del catálogo completo cuando el filtro está vacío. |
| **I-17** | El slug no está restringido a kebab-case por el contrato actual. | No existe `pattern` en el esquema; la convención es editorial. |

## PASO 4 DE 6: Diccionario de Tipos de Datos

Los ejemplos de esta sección provienen de los datos semilla y de la respuesta actual de la API en `http://127.0.0.1:8000`.

### 4.1 Profile y catálogos

| Campo | Tipo | Formato / regla | Ejemplo real |
| --- | --- | --- | --- |
| `Profile.nombre` | `string` | Texto libre; nombre completo. | `Jahaziel Valencia Díaz` |
| `Profile.titulo` | `string` | Texto libre. | `Estudiante de IT2ID en la UPChiapas` |
| `Profile.formacion` | `string` | Texto libre. | `Ingeniería en Tecnologías de la Información e Innovación Digital` |
| `Profile.resumen` | `string` | Texto libre. | `Apasionado por el desarrollo de software, las bases de datos y la innovación digital.` |
| `Profile.ubicacion` | `string` | Ciudad y estado. | `Ocozocoautla de Espinoza, Chiapas` |
| `Profile.email` | `EmailStr` | Correo electrónico válido. | `diaz07jazi@gmail.com` |
| `Profile.enlaces` | `dict[str, HttpUrl]` | Claves de red social o sitio; valores URL absolutas. | `{"github": "https://github.com/elbicho07siu"}` |
| `Skill.id` | `integer` | Entero positivo único. | `1` |
| `Skill.nombre` | `string` | Nombre de la tecnología. | `Java` |
| `Skill.categoria` | `string` | Categoría declarada. | `Lenguajes` |
| `Skill.nivel` | `string` | Nivel declarado. | `Intermedio` |
| `Project.id` | `integer` | Entero positivo único. | `1` |
| `Project.nombre` | `string` | Nombre del proyecto. | `BakingDesk` |
| `Project.descripcion` | `string` | Texto descriptivo. | `API REST para gestionar pedidos de una cafetería, desplegada en AWS EC2 con MariaDB.` |
| `Project.tecnologias` | `array[string]` | Lista de tecnologías. | `["Java", "Javalin", "AWS", "MariaDB"]` |
| `Project.estado` | `string` | Estado libre del proyecto. | `Desplegada` |

### 4.2 BlogPost y BlogBlock

| Campo | Tipo | Formato / regla | Ejemplo real |
| --- | --- | --- | --- |
| `BlogPost.slug` | `string` | 1–160 caracteres; único. | `hola-mundo-build-in-public-upchiapas` |
| `BlogPost.titulo` | `string` | 3–160 caracteres. | `Hola mundo: construyendo en público desde UPChiapas` |
| `BlogPost.resumen` | `string` | 10–300 caracteres. | `Bienvenida al blog. Soy estudiante de IT2ID en la UPChiapas y aquí comparto el proceso.` |
| `BlogPost.categoria` | `string` | 2–80 caracteres. | `Bitácora UPChiapas` |
| `BlogPost.fecha` | `date` | ISO 8601 `YYYY-MM-DD`. | `2026-11-20` |
| `BlogPost.lectura_minutos` | `integer` | 1–240. | `5` |
| `BlogPost.tags` | `array[string]` | Lista de etiquetas. | `["Build in Public", "IT2ID", "UPChiapas"]` |
| `BlogPost.estado` | `string` | Enum `BORRADOR` o `PUBLICADO`. | `PUBLICADO` |
| `BlogPost.bloques` | `array[BlogBlock]` | Al menos un elemento. | `4 bloques en el artículo de bienvenida` |
| `BlogBlock.type` | `string` | Tipo de bloque. | `paragraph` |
| `BlogBlock.tono` | `string?` | Tono del callout. | `info` |
| `BlogBlock.titulo` | `string?` | Título opcional. | `Modelo de entrada con Pydantic` |
| `BlogBlock.texto` | `string?` | Texto del bloque. | `Bienvenido. Soy Jahaziel Valencia, estudiante de Ingeniería...` |
| `BlogBlock.lenguaje` | `string?` | Lenguaje del código. | `python` |
| `BlogBlock.codigo` | `string?` | Código fuente. | `class ArticuloIn(BaseModel): ...` |
| `BlogBlock.src` | `string?` | URL de recurso. | `null` en los datos actuales |
| `BlogBlock.alt` | `string?` | Texto alternativo. | `null` en los datos actuales |
| `BlogBlock.pie` | `string?` | Pie de recurso. | `null` en los datos actuales |

### 4.3 ContactMessage y DashboardMetrics

| Campo | Tipo | Formato / regla | Ejemplo real o de contrato |
| --- | --- | --- | --- |
| `ContactMessage.id` | `integer` | Secuencial generado por el servidor. | `1` |
| `ContactMessage.nombre` | `string` | 2–80 caracteres. | `Jahaziel Valencia Díaz` |
| `ContactMessage.email` | `EmailStr` | Correo válido. | `diaz07jazi@gmail.com` |
| `ContactMessage.asunto` | `string` | 3–120 caracteres. | `Colaboración en proyecto web` |
| `ContactMessage.mensaje` | `string` | 10–2000 caracteres. | `Me interesa colaborar en el desarrollo de una API REST.` |
| `ContactMessage.recibido_en` | `datetime` | ISO 8601 con zona UTC. | `2026-12-03T18:42:00Z` |
| `ContactMessage.idempotency_key` | `string?` | Máximo 128 caracteres; opcional. | `contacto-2026-001` |
| `DashboardMetrics.resumen.visitas_totales` | `integer` | Agregado de visitas. | `914` |
| `DashboardMetrics.resumen.visitantes_unicos` | `integer` | Agregado de visitantes únicos. | `594` |
| `DashboardMetrics.resumen.retencion_promedio` | `number` | Porcentaje con un decimal. | `85.4` |
| `DashboardMetrics.resumen.articulos_activos` | `integer` | Solo artículos `PUBLICADO`. | `3` |
| `DashboardMetrics.por_categoria[].categoria` | `string` | Categoría del artículo. | `Bitácora UPChiapas` |
| `DashboardMetrics.por_categoria[].visitas` | `integer` | Visitas agregadas de la categoría. | `401` |
| `DashboardMetrics.por_sitio[].sitio` | `string` | Sitio calculado: `Blog Dev` o `Portafolio`. | `Blog Dev` |
| `DashboardMetrics.por_sitio[].visitas` | `integer` | Visitas agregadas del sitio. | `636` |
| `DashboardMetrics.top_articulos[].slug` | `string` | Slug del artículo mejor rankeado. | `hola-mundo-build-in-public-upchiapas` |
| `DashboardMetrics.top_articulos[].visitas` | `integer` | Visitas estimadas del artículo. | `401` |

## PASO 5 DE 6: Especificación de Endpoints

### 5.0 Convenciones generales

- **URL base local:** `http://127.0.0.1:8000`
- **Prefijo de negocio:** `/api/v1`
- **Formato:** JSON UTF-8.
- **Autenticación:** no implementada; todos los endpoints son públicos.
- **Errores:** FastAPI devuelve `{"detail": ...}`. En validaciones, `detail` es una lista de objetos con `type`, `loc`, `msg` e `input`.
- **Cabecera de idempotencia:** `Idempotency-Key`, opcional y solo en `POST /api/v1/posts` y `POST /api/v1/contact`.
- **CORS:** habilitado para los orígenes locales de Landing Page, Blog Dev y JV CMS Studio, además de `https://elbicho07siu.github.io`.

### 5.1 GET /health

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /health` |
| **Reglas** | Endpoint de liveness. Lee `APP_NAME` y `ENVIRONMENT` del entorno; usa valores por defecto si no existen. No consulta almacenamiento. |
| **Entrada** | Ninguna. |
| **Salida 200** | `{"status": "ok", "app": "Portfolio & Blog API", "environment": "development"}` |
| **Códigos** | `200` correcto. No aplica `404`, `409` ni `422`. |

### 5.2 GET /api/v1/profile

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /api/v1/profile` |
| **Reglas** | Devuelve el recurso singleton `PROFILE`. No acepta parámetros. |
| **Entrada** | Ninguna. |
| **Salida 200** | Objeto `Profile` con `nombre`, `titulo`, `formacion`, `resumen`, `ubicacion`, `email` y `enlaces`. |
| **Códigos** | `200` correcto. No aplica `404`, `409` ni `422`. |

```json
{
  "nombre": "Jahaziel Valencia Díaz",
  "titulo": "Estudiante de IT2ID en la UPChiapas",
  "formacion": "Ingeniería en Tecnologías de la Información e Innovación Digital",
  "resumen": "Apasionado por el desarrollo de software, las bases de datos y la innovación digital.",
  "ubicacion": "Ocozocoautla de Espinoza, Chiapas",
  "email": "diaz07jazi@gmail.com",
  "enlaces": {
    "github": "https://github.com/elbicho07siu",
    "instagram": "https://www.instagram.com/jazi_vd/",
    "blog": "https://elbicho07siu.github.io/"
  }
}
```

### 5.3 GET /api/v1/skills

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /api/v1/skills` |
| **Reglas** | Devuelve la lista completa de habilidades. No acepta filtros ni paginación. |
| **Entrada** | Ninguna. |
| **Salida 200** | `array[Skill]`; actualmente 12 elementos. |
| **Códigos** | `200` correcto. No aplica `404`, `409` ni `422`. |

```json
[
  {"id": 1, "nombre": "Java", "categoria": "Lenguajes", "nivel": "Intermedio"},
  {"id": 2, "nombre": "Python", "categoria": "Lenguajes", "nivel": "Intermedio"}
]
```

### 5.4 GET /api/v1/projects

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /api/v1/projects` |
| **Reglas** | Devuelve los proyectos. Acepta `?tech=` para filtrar por coincidencia parcial y sin distinguir mayúsculas. Si el filtro está vacío, devuelve todos. |
| **Entrada** | Query opcional `tech` (string). Ejemplo: `?tech=Java`. |
| **Salida 200** | `array[Project]`; actualmente 4 proyectos. |
| **Códigos** | `200` correcto. No aplica `404` ni `409`. Un `422` solo ocurriría si el framework no pudiera interpretar el tipo de la query. |

```json
[
  {
    "id": 1,
    "nombre": "BakingDesk",
    "descripcion": "API REST para gestionar pedidos de una cafetería, desplegada en AWS EC2 con MariaDB como base de datos.",
    "tecnologias": ["Java", "Javalin", "AWS", "MariaDB"],
    "estado": "Desplegada"
  }
]
```

### 5.5 GET /api/v1/posts

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /api/v1/posts` |
| **Reglas** | Devuelve todos los artículos, incluidos `BORRADOR` y `PUBLICADO`. Acepta `?category=` con coincidencia exacta sin distinguir mayúsculas; un valor vacío devuelve todo. |
| **Entrada** | Query opcional `category` (string). Ejemplo: `?category=Bitácora UPChiapas`. |
| **Salida 200** | `array[BlogPost]`; actualmente 3 artículos. |
| **Códigos** | `200` correcto. No aplica `404` ni `409`. Un `422` solo ocurriría ante un tipo de query inválido. |

```json
[
  {
    "slug": "hola-mundo-build-in-public-upchiapas",
    "titulo": "Hola mundo: construyendo en público desde UPChiapas",
    "categoria": "Bitácora UPChiapas",
    "fecha": "2026-11-20",
    "lectura_minutos": 5,
    "estado": "PUBLICADO",
    "tags": ["Build in Public", "IT2ID", "UPChiapas"]
  }
]
```

### 5.6 GET /api/v1/posts/{slug}

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /api/v1/posts/{slug}` |
| **Reglas** | Busca un artículo por coincidencia exacta de `slug`. Devuelve el artículo completo, incluidos sus bloques. |
| **Entrada** | Path param obligatorio `slug` (string). |
| **Salida 200** | Objeto `BlogPost` completo. |
| **Códigos** | `200` encontrado; `404` si no existe el slug. No aplica `409`; `422` no se espera para un slug textual. |

```json
{
  "slug": "hola-mundo-build-in-public-upchiapas",
  "titulo": "Hola mundo: construyendo en público desde UPChiapas",
  "resumen": "Bienvenida al blog. Soy estudiante de IT2ID en la UPChiapas y aquí comparto el proceso.",
  "categoria": "Bitácora UPChiapas",
  "fecha": "2026-11-20",
  "lectura_minutos": 5,
  "tags": ["Build in Public", "IT2ID", "UPChiapas"],
  "estado": "PUBLICADO",
  "bloques": [
    {
      "type": "paragraph",
      "texto": "Bienvenido. Soy Jahaziel Valencia, estudiante de Ingeniería en Tecnologías de la Información e Innovación Digital."
    },
    {
      "type": "callout",
      "tono": "info",
      "texto": "La regla del blog es 70% técnico / 30% estilo de vida."
    }
  ]
}
```

Error `404`:

```json
{"detail": "No existe el artículo con slug 'slug-inexistente'"}
```

### 5.7 POST /api/v1/posts

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `POST /api/v1/posts` |
| **Reglas** | Crea un artículo. Valida el cuerpo con `BlogPostCreate`. Si no se envía `fecha`, usa la fecha actual. Si no se envían `tags`, usa `[]`. `estado` por defecto es `PUBLICADO`. Acepta `Idempotency-Key` opcional de máximo 128 caracteres. |
| **Entrada** | Body `BlogPostCreate` obligatorio. Cabecera opcional `Idempotency-Key`. |
| **Salida 201** | Objeto `BlogPost` creado, con fecha y tags normalizados. |
| **Códigos** | `201` creado; `400` si `Idempotency-Key` supera 128 caracteres; `409` si el slug ya existe o la clave ya fue procesada; `422` si falla la validación del cuerpo. |

```json
{
  "titulo": "API REST en producción: siguientes pasos",
  "slug": "api-rest-en-produccion-siguientes-pasos",
  "categoria": "Dev & Proyectos",
  "resumen": "Notas sobre despliegue, variables de entorno y monitoreo de una API FastAPI.",
  "lectura_minutos": 8,
  "estado": "BORRADOR",
  "bloques": [
    {"type": "paragraph", "texto": "Este artículo documenta el camino a producción."}
  ],
  "tags": ["FastAPI", "Despliegue"]
}
```

Respuesta `201` (resumida):

```json
{
  "slug": "api-rest-en-produccion-siguientes-pasos",
  "titulo": "API REST en producción: siguientes pasos",
  "categoria": "Dev & Proyectos",
  "fecha": "2026-12-03",
  "lectura_minutos": 8,
  "tags": ["FastAPI", "Despliegue"],
  "estado": "BORRADOR"
}
```

### 5.8 PUT /api/v1/posts/{slug}

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `PUT /api/v1/posts/{slug}` |
| **Reglas** | Actualización parcial. Solo aplica los campos enviados (`exclude_unset`) y descarta valores `null` (`exclude_none`). Si se cambia el slug, debe ser único. No acepta `Idempotency-Key`. |
| **Entrada** | Path param `slug` actual. Body `BlogPostUpdate` con campos opcionales. |
| **Salida 200** | Objeto `BlogPost` actualizado. |
| **Códigos** | `200` actualizado; `404` si el slug actual no existe; `409` si el nuevo slug ya pertenece a otro artículo; `422` si falla la validación. |

```json
{"titulo": "Hola mundo: construyendo en público desde UPChiapas (actualizado)"}
```

### 5.9 DELETE /api/v1/posts/{slug}

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `DELETE /api/v1/posts/{slug}` |
| **Reglas** | Elimina el artículo que coincida exactamente con el slug. No elimina bloques por separado porque pertenecen al artículo. |
| **Entrada** | Path param obligatorio `slug`. |
| **Salida 200** | `{"mensaje": "Artículo eliminado correctamente", "slug": "..."}`. No se usa `204`. |
| **Códigos** | `200` eliminado; `404` si no existe. No aplica `409` ni `422` para un slug textual. |

### 5.10 POST /api/v1/contact

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `POST /api/v1/contact` |
| **Reglas** | Valida el mensaje con `ContactoIn`. Acepta `Idempotency-Key` opcional de máximo 128 caracteres. Genera `id` secuencial y `recibido_en` en UTC. No envía correo ni persiste en base de datos. |
| **Entrada** | Body `ContactoIn` obligatorio. Cabecera opcional `Idempotency-Key`. |
| **Salida 201** | `ContactoOut` con `id`, datos del mensaje, `recibido_en` e `idempotency_key`. |
| **Códigos** | `201` registrado; `400` si la clave supera 128 caracteres; `409` si la clave ya fue procesada; `422` si falla la validación. |

```json
{
  "nombre": "Jahaziel Valencia Díaz",
  "email": "diaz07jazi@gmail.com",
  "asunto": "Colaboración en proyecto web",
  "mensaje": "Me interesa colaborar en el desarrollo de una API REST."
}
```

Respuesta `201` (resumida):

```json
{
  "id": 1,
  "nombre": "Jahaziel Valencia Díaz",
  "email": "diaz07jazi@gmail.com",
  "asunto": "Colaboración en proyecto web",
  "mensaje": "Me interesa colaborar en el desarrollo de una API REST.",
  "recibido_en": "2026-12-03T18:42:00Z",
  "idempotency_key": "contacto-2026-001"
}
```

### 5.11 GET /api/v1/cms/metrics

| Elemento | Especificación |
| --- | --- |
| **Método y ruta** | `GET /api/v1/cms/metrics` |
| **Reglas** | Calcula las métricas desde `POSTS` en cada solicitud. No usa analítica externa. Genera resumen global, métricas por categoría, métricas por sitio y hasta 5 artículos en el ranking. |
| **Entrada** | Ninguna. |
| **Salida 200** | Objeto `DashboardMetricsOut` con `resumen`, `por_categoria`, `por_sitio` y `top_articulos`. |
| **Códigos** | `200` correcto. No aplica `404`, `409` ni `422`. |

```json
{
  "resumen": {
    "visitas_totales": 914,
    "visitantes_unicos": 594,
    "retencion_promedio": 85.4,
    "articulos_activos": 3
  },
  "por_sitio": [
    {"sitio": "Blog Dev", "articulos": 2, "visitas": 636, "visitantes_unicos": 441, "retencion_promedio": 87.0},
    {"sitio": "Portafolio", "articulos": 1, "visitas": 278, "visitantes_unicos": 153, "retencion_promedio": 82.0}
  ],
  "top_articulos": [
    {
      "slug": "hola-mundo-build-in-public-upchiapas",
      "titulo": "Hola mundo: construyendo en público desde UPChiapas",
      "categoria": "Bitácora UPChiapas",
      "estado": "PUBLICADO",
      "visitas": 401,
      "visitantes_unicos": 305,
      "retencion_promedio": 84.0
    }
  ]
}
```

### 5.12 Resumen de códigos HTTP

| Endpoint | 200 | 201 | 400 | 404 | 409 | 422 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| `GET /health` | Sí | — | — | — | — | — |
| `GET /api/v1/profile` | Sí | — | — | — | — | — |
| `GET /api/v1/skills` | Sí | — | — | — | — | — |
| `GET /api/v1/projects` | Sí | — | — | — | — | Caso teórico |
| `GET /api/v1/posts` | Sí | — | — | — | — | Caso teórico |
| `GET /api/v1/posts/{slug}` | Sí | — | — | Sí | — | — |
| `POST /api/v1/posts` | — | Sí | Sí | — | Sí | Sí |
| `PUT /api/v1/posts/{slug}` | Sí | — | — | Sí | Sí | Sí |
| `DELETE /api/v1/posts/{slug}` | Sí | — | — | Sí | — | — |
| `POST /api/v1/contact` | — | Sí | Sí | — | Sí | Sí |
| `GET /api/v1/cms/metrics` | Sí | — | — | — | — | — |

## PASO 6 DE 6: Tabla de Relevo y Priorización

### 6.1 Matriz de responsabilidades

| Consumidor | Prioridad | Responsabilidad principal | Endpoints que consume | Relevo con la API |
| --- | :---: | --- | --- | --- |
| **API `portfolio-blog-api`** | **Crítica (P0)** | Definir el contrato, validar datos, mantener el estado en memoria, calcular métricas y exponer documentación. | Todos | Entrega contrato y datos semilla; es la fuente de verdad. |
| **Landing Page** | **Alta (P1)** | Presentar el perfil profesional, habilidades y proyectos; enviar el formulario de contacto. | `GET /api/v1/profile`, `GET /api/v1/skills`, `GET /api/v1/projects`, `POST /api/v1/contact` | Recibe datos de solo lectura y confirma el envío del contacto. No modifica artículos. |
| **Blog Dev** | **Alta (P1)** | Renderizar el listado y el detalle de artículos para lectores públicos. | `GET /api/v1/posts`, `GET /api/v1/posts/{slug}` | Recibe el contrato de lectura; no crea ni edita contenido. |
| **JV CMS Studio** | **Crítica (P0)** | Administrar artículos y visualizar el Dashboard editorial. | `GET/POST/PUT/DELETE /api/v1/posts`, `GET /api/v1/cms/metrics`, `GET /api/v1/profile` | Recibe el contrato de escritura y métricas; sus cambios alimentan a Blog Dev y al Dashboard. |

### 6.2 Secuencia de relevo

1. **API:** congela el contrato `/api/v1`, los esquemas Pydantic, los datos semilla y los códigos de error.
2. **Landing Page:** integra los endpoints de perfil, habilidades, proyectos y contacto; valida que los datos rendericen sin transformaciones incompatibles.
3. **Blog Dev:** integra el listado y el detalle de artículos; valida slugs, estados y bloques.
4. **JV CMS Studio:** integra el CRUD de artículos y el Dashboard; verifica que un cambio en el CMS se refleje en las consultas posteriores.
5. **Verificación conjunta:** probar `200`, `201`, `404`, `409` y `422`; comprobar CORS; reiniciar la API y documentar que el estado vuelve a los datos semilla.

### 6.3 Priorización de entrega

| Orden | Frente | Criterio de aceptación |
| :---: | --- | --- |
| **1** | Contrato y lectura base de la API | Perfil, skills, projects y posts responden `200` con datos válidos. |
| **2** | Escritura editorial y métricas | El CMS crea, edita y elimina artículos; los conflictos de slug devuelven `409`; las métricas reflejan el estado actual. |
| **3** | Consumo público | Landing Page y Blog Dev muestran la información sin duplicar datos ni romper el contrato. |
| **4** | Contacto y endurecimiento | El formulario responde `201`, la idempotencia evita duplicados y la validación devuelve `422` cuando corresponde. |

### 6.4 Regla de relevo

La API es la **única fuente de verdad** del contenido. Landing Page y Blog Dev solo leen y presentan; JV CMS Studio es el único consumidor que escribe artículos. Cualquier cambio de contrato debe comunicarse primero a la API y después replicarse en los tres consumidores, manteniendo la compatibilidad de `/api/v1`.

