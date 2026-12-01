"""Dependencias compartidas para las rutas de FastAPI."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente, Nino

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


def docente_actual(request: Request, sesion: SesionDep) -> Docente:
    """Obtiene el docente autenticado en la sesión o responde 401."""
    docente_id = request.session.get("docente_id")
    if not docente_id:
        raise HTTPException(status_code=401, detail="Sesión de docente requerida")

    docente = sesion.get(Docente, docente_id)
    if docente is None:
        raise HTTPException(status_code=401, detail="Sesión de docente inválida")
    return docente


NinoActualDep = Annotated[Nino, Depends(nino_actual)]
DocenteActualDep = Annotated[Docente, Depends(docente_actual)]
