"""Rutas REST para autenticación del docente."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import DocenteIngresoEntrada, DocenteSalida, FilaReporte
from app.rutas.dependencias import DocenteActualDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

router = APIRouter(tags=["Docente"])


@router.post("/api/docente/ingreso", response_model=DocenteSalida)
def ingreso_docente(
    datos: DocenteIngresoEntrada, request: Request, sesion: SesionDep
) -> DocenteSalida:
    """Autentica al docente y guarda su identificador en la sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    request.session["docente_id"] = docente.id
    return DocenteSalida(usuario=docente.usuario)


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salida_docente(request: Request) -> Response:
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/api/reporte", response_model=list[FilaReporte])
def obtener_reporte(
    docente: DocenteActualDep,
    sesion: SesionDep,
    alias: str | None = None,
) -> list[FilaReporte]:
    """Devuelve el resumen de progreso de los niños de la clase."""
    _ = docente
    return servicio_reporte.generar_reporte(sesion, alias)
