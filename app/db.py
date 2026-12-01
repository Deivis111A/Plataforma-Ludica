"""Configuración de la conexión a la base de datos y sesiones."""

import os

from sqlmodel import Session, SQLModel, create_engine

URL_BASE_DATOS = os.getenv("DATABASE_URL", "sqlite:///./plataforma.db")
argumentos = {"check_same_thread": False} if URL_BASE_DATOS.startswith("sqlite") else {}

motor = create_engine(URL_BASE_DATOS, connect_args=argumentos)


def crear_tablas() -> None:
    """Crea en la base de datos todas las tablas definidas en los modelos."""
    import app.modelos  # noqa: F401

    SQLModel.metadata.create_all(motor)


def obtener_sesion():
    """Entrega una sesión de base de datos por petición."""
    with Session(motor) as sesion:
        yield sesion
