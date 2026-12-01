"""Rutas REST para el ingreso y sesión del niño."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import IngresoEntrada, NinoSalida
from app.rutas.dependencias import NinoActualDep, SesionDep
from app.servicios import ninos as servicio_ninos

router = APIRouter(tags=["Niños"])


@router.get("/api/clases/{codigo}/ninos", response_model=list[NinoSalida])
def listar_ninos(codigo: str, sesion: SesionDep) -> list[NinoSalida]:
    """Lista los niños registrados en una clase."""
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    return ninos


@router.post("/api/ingreso", response_model=NinoSalida)
def ingreso(datos: IngresoEntrada, request: Request, sesion: SesionDep) -> NinoSalida:
    """Guarda el avatar elegido y abre la sesión del niño."""
    nino = servicio_ninos.ingresar_nino(sesion, datos.codigo, datos.nino_id, datos.avatar)
    if nino is None:
        raise HTTPException(status_code=404, detail="Clase o niño no encontrado")
    request.session["nino_id"] = nino.id
    return nino


@router.get("/api/yo", response_model=NinoSalida)
def yo(nino: NinoActualDep) -> NinoSalida:
    """Devuelve los datos del niño autenticado en la sesión."""
    return NinoSalida.model_validate(nino)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salida(request: Request) -> Response:
    """Cierra la sesión del niño."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
