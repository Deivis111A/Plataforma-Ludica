"""Esquemas de Pydantic para validar entradas y salidas de la API."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AVATARES = ("colibri", "tortuga", "delfin", "jaguar", "buho", "rana")
AvatarTipo = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoSalida(BaseModel):
    """Representación pública de un niño en una clase o sesión."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str


class IngresoEntrada(BaseModel):
    """Datos enviados por un niño para ingresar con código de clase, alias y avatar."""

    codigo: str
    nino_id: int
    avatar: AvatarTipo


class PreguntaEntrada(BaseModel):
    """Datos requeridos para crear o actualizar una pregunta."""

    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @model_validator(mode="after")
    def validar_respuesta_en_opciones(self) -> "PreguntaEntrada":
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class PreguntaSalida(BaseModel):
    """Representación de una pregunta devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadEntrada(BaseModel):
    """Datos requeridos para crear o actualizar una actividad con sus preguntas."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int = Field(ge=1)
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo_no_vacio(cls, valor: str) -> str:
        if not valor.strip():
            raise ValueError("El título de la actividad no puede estar vacío.")
        return valor


class ActividadSalida(BaseModel):
    """Representación de una actividad con sus preguntas devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaSalida]


class PreguntaJuegoSalida(BaseModel):
    """Representación de una pregunta para jugar, sin incluir la respuesta correcta."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJuegoSalida(BaseModel):
    """Actividad con sus preguntas listas para jugar sin respuestas correctas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJuegoSalida]


class RespuestaEntrada(BaseModel):
    """Respuesta enviada por el niño para una pregunta."""

    pregunta_id: int
    respuesta: str


class RespuestaSalida(BaseModel):
    """Resultado de verificar una respuesta en el servidor."""

    correcta: bool
    respuesta_correcta: str


class IntentoEntrada(BaseModel):
    """Datos para registrar un intento al finalizar una actividad."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos(self) -> "IntentoEntrada":
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden superar el total de preguntas.")
        return self


class IntentoSalida(BaseModel):
    """Resultado del intento registrado con su porcentaje calculado."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime


class DocenteIngresoEntrada(BaseModel):
    """Credenciales enviadas por el docente para iniciar sesión."""

    usuario: str
    contrasena: str


class DocenteSalida(BaseModel):
    """Representación pública del docente autenticado."""

    usuario: str


class FilaReporte(BaseModel):
    """Resumen de progreso de un niño para el reporte del docente."""

    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int
