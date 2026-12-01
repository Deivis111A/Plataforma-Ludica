"""Lógica de negocio para el reporte de progreso por niño."""

from sqlmodel import Session, select

from app.esquemas import FilaReporte
from app.modelos import Intento, Nino


def generar_reporte(sesion: Session, alias: str | None = None) -> list[FilaReporte]:
    """Calcula intentos, actividades completadas y tiempo de juego por niño."""
    ninos = sesion.exec(select(Nino).order_by(Nino.alias, Nino.id)).all()
    filtro = alias.strip().lower() if alias else ""
    if filtro:
        ninos = [nino for nino in ninos if filtro in nino.alias.lower()]

    filas: list[FilaReporte] = []
    for nino in ninos:
        intentos = sesion.exec(select(Intento).where(Intento.nino_id == nino.id)).all()
        actividades_completadas = len({intento.actividad_id for intento in intentos})
        tiempo_juego_segundos = sum(intento.duracion_segundos for intento in intentos)
        filas.append(
            FilaReporte(
                nino_id=nino.id,
                alias=nino.alias,
                avatar=nino.avatar,
                intentos=len(intentos),
                actividades_completadas=actividades_completadas,
                tiempo_juego_segundos=tiempo_juego_segundos,
            )
        )
    return filas
