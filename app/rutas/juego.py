"""Rutas REST para jugar actividades, validar respuestas y registrar intentos."""

from fastapi import APIRouter, HTTPException, status

from app.esquemas import (
    ActividadJuegoSalida,
    IntentoEntrada,
    IntentoSalida,
    RespuestaEntrada,
    RespuestaSalida,
)
from app.rutas.dependencias import NinoActualDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(tags=["Juego"])


@router.get("/api/actividades/{actividad_id}/jugar", response_model=ActividadJuegoSalida)
def jugar_actividad(
    actividad_id: int, nino: NinoActualDep, sesion: SesionDep
) -> ActividadJuegoSalida:
    """Entrega las preguntas de una actividad sin incluir las respuestas correctas."""
    _ = nino
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return actividad


@router.post("/api/actividades/{actividad_id}/respuestas", response_model=RespuestaSalida)
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaEntrada,
    nino: NinoActualDep,
    sesion: SesionDep,
) -> RespuestaSalida:
    """Verifica en el servidor si la respuesta elegida es correcta."""
    _ = nino
    resultado = servicio_juego.verificar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada en la actividad")
    return resultado


@router.post("/api/intentos", response_model=IntentoSalida, status_code=status.HTTP_201_CREATED)
def crear_intento(
    datos: IntentoEntrada, nino: NinoActualDep, sesion: SesionDep
) -> IntentoSalida:
    """Guarda el intento de una actividad completada por el niño de la sesión."""
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/api/progreso")
def obtener_progreso(nino: NinoActualDep, sesion: SesionDep) -> dict:
    """Devuelve el estado de progreso del niño en la mecánica actual."""
    return servicio_mecanica.progreso(sesion, nino.id)
