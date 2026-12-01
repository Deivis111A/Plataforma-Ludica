# STATE.md

## Estado actual

Especificación del MVP (`specs/spec.md` y `specs/respuestas-cliente.md`), modelo de datos (`app/modelos/__init__.py`, `app/db.py` y diagrama entidad-relación en `specs/plan.md`), API CRUD de actividades (`/api/actividades`) y carga inicial idempotente del curso Inglés (`app/datos_iniciales.py`) terminados y verificados con las 21 pruebas en verde y Ruff sin errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-23 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-23 | Agregar endpoint GET /api/version | Exponer la versión centralizada del proyecto según arquitectura |
| 2026-11-30 | Separar esquemas Pydantic en `app/esquemas.py` y lógica CRUD en `app/servicios/actividades.py` | Mantener las rutas limpias, validar entradas con 422 y respetar la arquitectura por capas |
| 2026-11-30 | Usar `Annotated[Session, Depends(obtener_sesion)]` en rutas | Cumplir la regla B008 de Ruff evitando `Depends` como valor por defecto |
| 2026-11-30 | Ejecutar carga inicial idempotente en `lifespan` verificando si existe alguna `Clase` | Garantizar contenido inicial de Inglés en Render sin duplicar datos al reiniciar |

## Siguiente paso

Taller 9: entrada del niño con código de clase, alias y avatar, pantalla de juego y regla de la mecánica Niveles.
