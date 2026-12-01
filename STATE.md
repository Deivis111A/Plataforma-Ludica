# STATE.md

## Estado actual

Producto mínimo viable (MVP) completo en su **versión 1.0.0** para el curso **Inglés** con la mecánica **Niveles**. Incluye entrada del niño con sesión firmada, pantalla de juego con verificación de respuestas en el servidor, mecánica Niveles en módulo aislado, acceso del docente con hash PBKDF2-SHA256, reporte de progreso, documentación en `README.md` y 71 pruebas automatizadas en verde.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-23 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-23 | Agregar endpoint GET /api/version | Exponer la versión centralizada del proyecto según arquitectura |
| 2026-11-30 | Separar esquemas Pydantic en `app/esquemas.py` y lógica CRUD en `app/servicios/actividades.py` | Mantener las rutas limpias, validar entradas con 422 y respetar la arquitectura por capas |
| 2026-11-30 | Usar `Annotated[Session, Depends(obtener_sesion)]` en rutas | Cumplir la regla B008 de Ruff evitando `Depends` como valor por defecto |
| 2026-11-30 | Ejecutar carga inicial idempotente en `lifespan` verificando si existe alguna `Clase` | Garantizar contenido inicial de Inglés en Render sin duplicar datos al reiniciar |
| 2026-11-30 | Verificar respuestas en el servidor y omitir `respuesta_correcta` en `/jugar` | Evitar que el navegador conozca las respuestas correctas antes de responder |
| 2026-11-30 | Guardar contraseñas del docente con PBKDF2-SHA256 (600 000 iteraciones y sal de 16 bytes) | Proteger credenciales sin almacenar texto plano ni usar dependencias externas |
| 2026-11-30 | Guardar `Intento.fecha` en hora de Colombia (`UTC-5`) con `Column(DateTime)` | Evitar desfases de fecha frente a UTC en Render y errores de SQLModel con fechas sin zona |

## Siguiente paso

Implementar las actividades extra opcionales: columna con el estado de la mecánica Niveles (mejor porcentaje por nivel) en `/docente/reporte` y exportación del reporte a CSV (`/docente/reporte.csv`).
