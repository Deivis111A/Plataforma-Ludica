"""Regla de negocio de la mecánica Niveles."""

from sqlmodel import Session, select

from app.modelos import Actividad, Intento

UMBRAL = 80


def niveles_abiertos(sesion: Session, nino_id: int) -> list[int]:
    """Devuelve en orden los valores de orden de las actividades abiertas para el niño."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden, Actividad.id)).all()
    if not actividades:
        return []

    intentos = sesion.exec(select(Intento).where(Intento.nino_id == nino_id)).all()
    mejor_porcentaje: dict[int, float] = {}
    for intento in intentos:
        if intento.total <= 0:
            continue
        porcentaje = (intento.aciertos * 100) / intento.total
        anterior = mejor_porcentaje.get(intento.actividad_id, 0.0)
        if porcentaje > anterior:
            mejor_porcentaje[intento.actividad_id] = porcentaje

    abiertos = [actividades[0].orden]
    for indice in range(len(actividades) - 1):
        actual = actividades[indice]
        siguiente = actividades[indice + 1]
        if actual.orden in abiertos and mejor_porcentaje.get(actual.id, 0.0) >= UMBRAL:
            abiertos.append(siguiente.orden)

    return abiertos


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Gancho invocado al guardar un intento; en Niveles se calcula dinámicamente."""
    _ = (sesion, nino_id)
    return None


def progreso(sesion: Session, nino_id: int) -> dict[str, list[int]]:
    """Devuelve el progreso del niño según el contrato de la mecánica Niveles."""
    return {"niveles_abiertos": niveles_abiertos(sesion, nino_id)}
