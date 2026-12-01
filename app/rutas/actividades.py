"""Rutas REST para la gestión de actividades del curso."""

from fastapi import APIRouter, HTTPException, Response, status

from app.esquemas import ActividadEntrada, ActividadSalida
from app.rutas.dependencias import DocenteActualDep, SesionDep
from app.servicios import actividades as servicio_actividades

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])


@router.get("", response_model=list[ActividadSalida])
def listar(sesion: SesionDep) -> list[ActividadSalida]:
    """Lista las actividades del curso ordenadas por su campo orden."""
    return servicio_actividades.listar_actividades(sesion)


@router.post("", response_model=ActividadSalida, status_code=status.HTTP_201_CREATED)
def crear(
    datos: ActividadEntrada, docente: DocenteActualDep, sesion: SesionDep
) -> ActividadSalida:
    """Crea una nueva actividad con sus preguntas."""
    _ = docente
    return servicio_actividades.crear_actividad(sesion, datos)


@router.get("/{actividad_id}", response_model=ActividadSalida)
def obtener(actividad_id: int, sesion: SesionDep) -> ActividadSalida:
    """Obtiene una actividad específica por su identificador."""
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return actividad


@router.put("/{actividad_id}", response_model=ActividadSalida)
def actualizar(
    actividad_id: int,
    datos: ActividadEntrada,
    docente: DocenteActualDep,
    sesion: SesionDep,
) -> ActividadSalida:
    """Actualiza una actividad existente y reemplaza sus preguntas."""
    _ = docente
    actividad = servicio_actividades.actualizar_actividad(sesion, actividad_id, datos)
    if actividad is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(
    actividad_id: int, docente: DocenteActualDep, sesion: SesionDep
) -> Response:
    """Elimina una actividad y sus preguntas asociadas."""
    _ = docente
    eliminada = servicio_actividades.eliminar_actividad(sesion, actividad_id)
    if not eliminada:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
