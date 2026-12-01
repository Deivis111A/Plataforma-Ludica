"""Dependencias compartidas para las rutas de FastAPI."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Obtiene el niño autenticado en la sesión o responde 401."""
    nino_id = request.session.get("nino_id")
    if not nino_id:
        raise HTTPException(status_code=401, detail="Sesión de niño requerida")

    nino = sesion.get(Nino, nino_id)
    if nino is None:
        raise HTTPException(status_code=401, detail="Sesión de niño inválida")
    return nino


NinoActualDep = Annotated[Nino, Depends(nino_actual)]
