"""Datos iniciales en memoria. Sin base de datos externa por ahora."""

PROFILE = {
    "nombre": "Jahaziel Valencia Díaz",
    "titulo": "Estudiante de IT2ID en la UPChiapas",
    "formacion": "Ingeniería en Tecnologías de la Información e Innovación Digital",
    "resumen": (
        "Apasionado por el desarrollo de software, las bases de datos y la innovación digital. "
        "Comparto en público lo que aprendo en la UPChiapas, los proyectos que construyo y "
        "la disciplina que aplico también fuera del editor."
    ),
    "ubicacion": "Ocozocoautla de Espinoza, Chiapas",
    "email": "diaz07jazi@gmail.com",
    "enlaces": {
        "github": "https://github.com/elbicho07siu",
        "instagram": "https://www.instagram.com/jazi_vd/",
        "blog": "https://elbicho07siu.github.io",
    },
}

SKILLS = [
    {"id": 1, "nombre": "Java", "categoria": "Lenguajes", "nivel": "Intermedio"},
    {"id": 2, "nombre": "Python", "categoria": "Lenguajes", "nivel": "Intermedio"},
    {"id": 3, "nombre": "C++", "categoria": "Lenguajes", "nivel": "En práctica"},
    {"id": 4, "nombre": "TypeScript", "categoria": "Lenguajes", "nivel": "En práctica"},
    {"id": 5, "nombre": "SQL", "categoria": "Datos", "nivel": "Intermedio"},
    {"id": 6, "nombre": "MariaDB", "categoria": "Datos", "nivel": "En práctica"},
    {"id": 7, "nombre": "React", "categoria": "Web", "nivel": "En práctica"},
    {"id": 8, "nombre": "FastAPI", "categoria": "Web", "nivel": "En práctica"},
    {"id": 9, "nombre": "HTML y CSS", "categoria": "Web", "nivel": "Intermedio"},
    {"id": 10, "nombre": "Git", "categoria": "Herramientas", "nivel": "Intermedio"},
    {"id": 11, "nombre": "Linux", "categoria": "Sistemas", "nivel": "En práctica"},
    {"id": 12, "nombre": "AWS EC2", "categoria": "Infraestructura", "nivel": "En práctica"},
]

PROJECTS = [
    {
        "id": 1,
        "nombre": "BakingDesk",
        "descripcion": (
            "API REST para gestionar pedidos de una cafetería, desplegada en AWS EC2 "
            "con MariaDB como base de datos."
        ),
        "tecnologias": ["Java", "Javalin", "AWS", "MariaDB"],
        "estado": "Desplegada",
    },
    {
        "id": 2,
        "nombre": "App Streamlit - Prueba de Hipótesis",
        "descripcion": (
            "Aplicación interactiva para explorar datos estadísticos con explicaciones "
            "en lenguaje natural mediante Gemini API."
        ),
        "tecnologias": ["Python", "Streamlit", "Gemini API"],
        "estado": "Completa",
    },
    {
        "id": 3,
        "nombre": "Proyecto Web - Café Chiapas",
        "descripcion": "Sitio web con menú, registro y diseño moderno para un negocio local.",
        "tecnologias": ["HTML", "CSS", "JavaScript"],
        "estado": "Completa",
    },
    {
        "id": 4,
        "nombre": "SwipeMarket",
        "descripcion": (
            "Descubrimiento inteligente y contacto seguro para la compra y venta "
            "de artículos cotidianos."
        ),
        "tecnologias": ["App móvil", "Diseño", "En desarrollo"],
        "estado": "En desarrollo",
    },
]

POSTS = [
    {
        "slug": "hola-mundo-build-in-public-upchiapas",
        "titulo": "Hola mundo: construyendo en público desde UPChiapas",
        "resumen": (
            "Bienvenida al blog. Soy estudiante de IT2ID en la UPChiapas y aquí comparto "
            "el proceso, no solo los resultados."
        ),
        "categoria": "Bitácora UPChiapas",
        "estado": "PUBLICADO",
        "fecha": "2026-11-20",
        "lectura_minutos": 5,
        "tags": ["Build in Public", "IT2ID", "UPChiapas"],
        "bloques": [
            {
                "type": "paragraph",
                "texto": (
                    "Bienvenido. Soy Jahaziel Valencia, estudiante de Ingeniería en "
                    "Tecnologías de la Información e Innovación Digital en la Universidad "
                    "Politécnica de Chiapas. Este es mi primer artículo."
                ),
            },
            {
                "type": "callout",
                "tono": "info",
                "texto": (
                    "La regla del blog es 70% técnico / 30% estilo de vida: código y "
                    "proyectos por una parte, universidad y entrenamiento por la otra."
                ),
            },
            {
                "type": "paragraph",
                "texto": (
                    "Build in Public significa mostrar el avance mientras sucede: lo que "
                    "aprendo, lo que se me complica y lo que decido hacer al respecto."
                ),
            },
            {
                "type": "callout",
                "tono": "tip",
                "texto": (
                    "Publicar en progreso no significa publicar sin criterio. Revisa que "
                    "la idea pueda ayudar a alguien más antes de compartirla."
                ),
            },
        ],
    },
    {
        "slug": "de-html-estatico-a-api-rest-portafolio-blog",
        "titulo": "De HTML estático a API REST: portafolio + blog con FastAPI y Pydantic",
        "resumen": (
            "Cómo pasar de un sitio estático a consumir una API REST: validación, "
            "códigos HTTP, CORS y variables de entorno."
        ),
        "categoria": "Dev & Proyectos",
        "estado": "PUBLICADO",
        "fecha": "2026-11-14",
        "lectura_minutos": 9,
        "tags": ["FastAPI", "Pydantic", "API REST", "CORS"],
        "bloques": [
            {
                "type": "paragraph",
                "texto": (
                    "Mi portafolio empezó siendo HTML y CSS puros. El siguiente paso fue "
                    "separar responsabilidades: un frontend que muestra datos y un backend "
                    "que los entrega mediante una API REST."
                ),
            },
            {
                "type": "code",
                "titulo": "Modelo de entrada con Pydantic",
                "lenguaje": "python",
                "codigo": (
                    "class ArticuloIn(BaseModel):\n"
                    "    titulo: str = Field(min_length=3, max_length=120)\n"
                    "    resumen: str = Field(max_length=240)\n\n"
                    "@app.post('/articulos', status_code=201)\n"
                    "def crear(articulo: ArticuloIn):\n"
                    "    return articulo.model_dump()"
                ),
            },
            {
                "type": "callout",
                "tono": "info",
                "texto": (
                    "Pydantic valida antes de la lógica del controlador. Un título corto "
                    "o un resumen demasiado largo responde 422 con los detalles."
                ),
            },
            {
                "type": "code",
                "titulo": "Cliente desde Vite",
                "lenguaje": "ts",
                "codigo": (
                    "const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';\n\n"
                    "const res = await fetch(API_URL + '/posts', {\n"
                    "  headers: { 'Content-Type': 'application/json' },\n"
                    "});\n"
                    "if (!res.ok) throw new Error('No se pudieron cargar los artículos');"
                ),
            },
            {
                "type": "callout",
                "tono": "warning",
                "texto": (
                    "Nunca subas .env al repositorio. En Vite, las variables con prefijo "
                    "VITE_ se incluyen en el bundle: úsalas para URLs públicas, no para secretos."
                ),
            },
            {
                "type": "paragraph",
                "texto": (
                    "El error más común es CORS. Si el frontend está en :5173 y el backend "
                    "en :8000, el navegador bloquea la petición hasta que el servidor "
                    "autorice ese origen."
                ),
            },
        ],
    },
    {
        "slug": "codigo-y-gym-universidad-sin-burnout",
        "titulo": "Código & Gym: universidad sin burnout",
        "resumen": (
            "Una semana realista para avanzar en proyectos de programación en la UPChiapas "
            "y entrenar sin agotarse."
        ),
        "categoria": "Código & Gym",
        "estado": "PUBLICADO",
        "fecha": "2026-11-08",
        "lectura_minutos": 6,
        "tags": ["Productividad", "Gym", "Hábitos"],
        "bloques": [
            {
                "type": "paragraph",
                "texto": (
                    "Llenar cada hora y llamar productividad al agotamiento es una trampa. "
                    "Mi semana tiene tres bloques de código, tres sesiones de entrenamiento "
                    "y un espacio fijo de revisión."
                ),
            },
            {
                "type": "code",
                "titulo": "Semana tipo",
                "lenguaje": "txt",
                "codigo": (
                    "lunes     · gym + repaso de clase\n"
                    "martes    · proyecto personal\n"
                    "miércoles · gym + tareas de la UPChiapas\n"
                    "jueves    · proyecto personal\n"
                    "viernes   · gym + lectura técnica\n"
                    "domingo   · descanso y planificación"
                ),
            },
            {
                "type": "callout",
                "tono": "tip",
                "texto": (
                    "Bloquea el tiempo, no solo la tarea. 'Escribir la sección de CORS de "
                    "10:00 a 11:30' es más accionable que 'avanzar en el blog'."
                ),
            },
            {
                "type": "callout",
                "tono": "warning",
                "texto": (
                    "Señales de burnout: dormir mal de forma continua, evitar el código que "
                    "antes te gustaba y sentir que descansar es perder el tiempo."
                ),
            },
        ],
    },
]
