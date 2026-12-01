"""Lógica de negocio para la gestión CRUD de actividades y preguntas."""

from sqlmodel import Session, select

from app.esquemas import ActividadEntrada, ActividadSalida, PreguntaSalida
from app.modelos import Actividad, Pregunta


def _construir_salida(sesion: Session, actividad: Actividad) -> ActividadSalida:
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad.id)
        .order_by(Pregunta.id)
    ).all()
    return ActividadSalida(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        orden=actividad.orden,
        preguntas=[PreguntaSalida.model_validate(pregunta) for pregunta in preguntas],
    )


def listar_actividades(sesion: Session) -> list[ActividadSalida]:
    """Devuelve todas las actividades ordenadas por su campo orden."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden, Actividad.id)).all()
    return [_construir_salida(sesion, actividad) for actividad in actividades]


def crear_actividad(sesion: Session, datos: ActividadEntrada) -> ActividadSalida:
    """Crea una actividad junto con sus preguntas."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.flush()

    for pregunta in datos.preguntas:
        sesion.add(
            Pregunta(
                enunciado=pregunta.enunciado,
                opciones=pregunta.opciones,
                respuesta_correcta=pregunta.respuesta_correcta,
                actividad_id=actividad.id,
            )
        )

    sesion.commit()
    sesion.refresh(actividad)
    return _construir_salida(sesion, actividad)


def obtener_actividad(sesion: Session, actividad_id: int) -> ActividadSalida | None:
    """Consulta una actividad por su identificador."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    return _construir_salida(sesion, actividad)


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: ActividadEntrada
) -> ActividadSalida | None:
    """Actualiza una actividad existente y reemplaza sus preguntas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden
    sesion.add(actividad)

    preguntas_anteriores = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas_anteriores:
        sesion.delete(pregunta)
    sesion.flush()

    for pregunta in datos.preguntas:
        sesion.add(
            Pregunta(
                enunciado=pregunta.enunciado,
                opciones=pregunta.opciones,
                respuesta_correcta=pregunta.respuesta_correcta,
                actividad_id=actividad.id,
            )
        )

    sesion.commit()
    sesion.refresh(actividad)
    return _construir_salida(sesion, actividad)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y todas sus preguntas asociadas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    preguntas = sesion.exec(select(Pregunta).where(Pregunta.actividad_id == actividad_id)).all()
    for pregunta in preguntas:
        sesion.delete(pregunta)

    sesion.delete(actividad)
    sesion.commit()
    return True
