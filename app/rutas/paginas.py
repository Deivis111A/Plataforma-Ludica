"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.esquemas import AVATARES
from app.rutas.dependencias import SesionDep
from app.servicios import ninos as servicio_ninos

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def formulario_entrar(request: Request):
    """Muestra el formulario para ingresar el código de la clase."""
    return plantillas.TemplateResponse(request, "entrar.html", {"aviso": None})


@router.post("/entrar", response_class=HTMLResponse)
def procesar_codigo(request: Request, codigo: Annotated[str, Form()]):
    """Redirige al formulario de elección de alias y avatar en mayúsculas."""
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio:
        return plantillas.TemplateResponse(
            request, "entrar.html", {"aviso": "Escribe el código de tu clase."}
        )
    return RedirectResponse(url=f"/entrar/{codigo_limpio}", status_code=303)


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def elegir_alias_y_avatar(codigo: str, request: Request, sesion: SesionDep):
    """Muestra los alias de la clase y los 6 avatares disponibles."""
    codigo_limpio = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo_limpio)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"aviso": f"No existe una clase con el código {codigo_limpio}."},
        )
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {"codigo": codigo_limpio, "ninos": ninos, "avatares": AVATARES},
    )


@router.post("/entrar/{codigo}", response_class=HTMLResponse)
def procesar_eleccion(
    codigo: str,
    request: Request,
    sesion: SesionDep,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
):
    """Guarda el avatar elegido, abre la sesión y redirige a /juego."""
    if avatar not in AVATARES:
        return RedirectResponse(url=f"/entrar/{codigo.strip().upper()}", status_code=303)
    nino = servicio_ninos.ingresar_nino(sesion, codigo, nino_id, avatar)
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"aviso": "No se pudo validar tu alias en esta clase."},
        )
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=303)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
