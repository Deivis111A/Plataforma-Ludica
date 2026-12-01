"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.esquemas import AVATARES
from app.modelos import Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import docentes as servicio_docentes
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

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


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Nino | None:
    nino_id = request.session.get("nino_id")
    if not nino_id:
        return None
    return sesion.get(Nino, nino_id)


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Muestra el saludo al niño, su avatar y la lista de actividades en orden."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=303)
    actividades = servicio_actividades.listar_actividades(sesion)
    abiertos = servicio_mecanica.niveles_abiertos(sesion, nino.id)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {"nino": nino, "actividades": actividades, "niveles_abiertos": abiertos},
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar_actividad(actividad_id: int, request: Request, sesion: SesionDep):
    """Muestra la pantalla interactiva para responder las preguntas de una actividad."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=303)
    actividades = servicio_actividades.listar_actividades(sesion)
    objetivo = next((a for a in actividades if a.id == actividad_id), None)
    abiertos = servicio_mecanica.niveles_abiertos(sesion, nino.id)
    if objetivo is None or objetivo.orden not in abiertos:
        return RedirectResponse(url="/juego", status_code=303)
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        return RedirectResponse(url="/juego", status_code=303)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"nino": nino, "actividad": actividad},
    )


@router.post("/salir")
def salir_nino(request: Request):
    """Cierra la sesión del niño y redirige a la entrada."""
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=303)


@router.get("/docente/ingreso", response_class=HTMLResponse)
def formulario_docente(request: Request):
    """Muestra el formulario de ingreso del docente."""
    return plantillas.TemplateResponse(request, "docente_ingreso.html", {"aviso": None})


@router.post("/docente/ingreso", response_class=HTMLResponse)
def procesar_ingreso_docente(
    request: Request,
    sesion: SesionDep,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
):
    """Autentica al docente y redirige al reporte si las credenciales son válidas."""
    docente = servicio_docentes.autenticar(sesion, usuario.strip(), contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"aviso": "Usuario o contraseña incorrectos."},
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(url="/docente/reporte", status_code=303)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )


def _docente_en_sesion(request: Request, sesion: SesionDep) -> Docente | None:
    docente_id = request.session.get("docente_id")
    if not docente_id:
        return None
    return sesion.get(Docente, docente_id)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_reporte(request: Request, sesion: SesionDep, alias: str | None = None):
    """Muestra la tabla de progreso por niño y un filtro por alias."""
    docente = _docente_en_sesion(request, sesion)
    if docente is None:
        return RedirectResponse(url="/docente/ingreso", status_code=303)
    filas = servicio_reporte.generar_reporte(sesion, alias)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {"filas": filas, "alias": alias or ""},
    )


@router.post("/docente/salir")
def salir_docente(request: Request):
    """Cierra la sesión del docente y redirige al formulario de ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse(url="/docente/ingreso", status_code=303)
