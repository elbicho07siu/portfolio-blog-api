# Portfolio & Blog API

API REST desarrollada con **FastAPI** y **Pydantic** para el portafolio personal, **Blog Dev** y **JV CMS Studio**. Expone el perfil, habilidades, proyectos, artículos del blog, el formulario de contacto y las métricas del Dashboard del CMS.

## Requisitos

- Python 3.10 o superior
- pip

## Ejecución local

```bash
# 1. Crear y activar el entorno virtual
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env

# 4. Iniciar el servidor
uvicorn app.main:app --reload
```

La API queda disponible en `http://127.0.0.1:8000`.

- Documentación interactiva: `http://127.0.0.1:8000/docs`
- Documentación ReDoc: `http://127.0.0.1:8000/redoc`
- Estado del servicio: `http://127.0.0.1:8000/health`

## Endpoints principales

| Método | Endpoint | Descripción |
| --- | --- | --- |
| `GET` | `/health` | Estado del servicio |
| `GET` | `/api/v1/profile` | Datos del perfil |
| `GET` | `/api/v1/skills` | Habilidades tecnológicas |
| `GET` | `/api/v1/projects` | Proyectos destacados; acepta `?tech=` |
| `GET` | `/api/v1/posts` | Lista artículos; acepta `?category=` |
| `GET` | `/api/v1/posts/{slug}` | Detalle de un artículo |
| `POST` | `/api/v1/posts` | Crea un artículo |
| `PUT` | `/api/v1/posts/{slug}` | Actualiza un artículo |
| `DELETE` | `/api/v1/posts/{slug}` | Elimina un artículo |
| `POST` | `/api/v1/contact` | Registra un mensaje de contacto |
| `GET` | `/api/v1/cms/metrics` | Métricas del Dashboard del CMS |

Los endpoints de escritura aceptan la cabecera opcional `Idempotency-Key` para evitar procesar dos veces la misma solicitud.

> Los datos se almacenan en memoria: al reiniciar el servidor se restablecen los artículos y mensajes de ejemplo.
