# Plataforma lúdica de cursos para niños

## Descripción

Aplicación web educativa orientada a niños de básica primaria (6 a 10 años) para el curso **Inglés** con la mecánica **Niveles**. Permite que los estudiantes ingresen sin correo electrónico mediante un código de clase, alias y avatar para resolver preguntas de opción múltiple en inglés, desbloqueando etapas progresivamente, mientras el docente administra el contenido y consulta el avance grupal.

## Funcionalidades

- **H1. Gestión de actividades:** el docente autenticado crea, consulta, actualiza y elimina actividades con sus preguntas mediante la API REST `/api/actividades`.
- **H2. Carga inicial idempotente:** al iniciar con la base de datos vacía, la plataforma registra automáticamente una clase de ejemplo (`ING101`), tres niños ficticios y tres actividades de inglés de cinco preguntas cada una.
- **H3. Entrada del niño:** el estudiante ingresa mediante código de clase, selección de alias y elección de uno de los seis avatares disponibles con sesión firmada.
- **H4. Pantalla de juego y retroalimentación:** el niño responde preguntas una a una con verificación en el servidor, retroalimentación inmediata y registro de cada intento en hora de Colombia.
- **H5. Regla de la mecánica Niveles:** el nivel 1 inicia abierto y cada nivel cuyo mejor intento alcance al menos el `80 %` de aciertos desbloquea el nivel siguiente de forma permanente.
- **H6. Reporte de progreso:** el docente autenticado consulta por cada niño la cantidad de intentos, las actividades completadas sin repetir y el tiempo total de juego, con filtro por alias.

## Requisitos

- Python 3.11 o superior.
- `pip` y `git` instalados en el equipo local.
- Variables de entorno configuradas para ejecución local o en producción (`SECRET_KEY`, `DOCENTE_CONTRASENA`, `DATABASE_URL`).

## Ejecución local

1. Crear y activar el entorno virtual en PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Instalar las dependencias del proyecto y herramientas de desarrollo:

```powershell
pip install -r requirements-dev.txt
```

3. Definir las variables de entorno en la sesión de PowerShell:

```powershell
$env:SECRET_KEY = "[clave secreta para firmar cookies]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

4. Iniciar el servidor de desarrollo:

```powershell
uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación interactiva en `http://127.0.0.1:8000/docs`.

## Pruebas

Para ejecutar la suite completa de pruebas automatizadas y la verificación de estilo con Ruff:

```powershell
python -m pytest -v
ruff check .
```

## Despliegue

El proyecto está configurado para desplegarse en Render mediante `render.yaml`, ejecutando la instalación de `requirements.txt` y el servidor con `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.

- En Render debe configurarse la variable de entorno `DOCENTE_CONTRASENA` en la pestaña **Environment** del servicio para crear el usuario docente inicial al arrancar.
- El flujo de integración continua en `.github/workflows/ci.yml` ejecuta `ruff check .`, `pytest -v` y la verificación de arranque sobre `/salud` en cada `push` a `main` y en cada `pull_request`. Render inicia el despliegue automático tras completarse las verificaciones en verde (`autoDeployTrigger: checksPass`).

## Dirección pública

Aplicación publicada en Render: <https://plataforma-ludica-dpem.onrender.com>

## Limitaciones conocidas

- En el plan gratuito de Render, la base de datos SQLite reside en un disco temporal que se reinicia con cada despliegue y al reactivar el servicio tras una suspensión por inactividad; en consecuencia, los intentos registrados se pierden y la aplicación recrea automáticamente el contenido inicial y el usuario docente al iniciar.
- El endpoint `GET /api/actividades` permanece público según el contrato de la historia H1 y expone el campo `respuesta_correcta` para la gestión de contenido, aunque la pantalla de juego utiliza `/api/actividades/{id}/jugar`, que omite las respuestas correctas.
- Al concluir una actividad, el navegador envía el conteo de aciertos a `POST /api/intentos` y el servidor valida únicamente su coherencia numérica frente al total de preguntas.
