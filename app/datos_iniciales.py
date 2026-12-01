"""Carga inicial idempotente de datos de ejemplo para el curso de Inglés."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

ACTIVIDADES_INICIALES = [
    {
        "titulo": "Greetings and Numbers",
        "descripcion": "Saludos básicos y números del 1 al 20 en inglés.",
        "orden": 1,
        "preguntas": [
            {
                "enunciado": "¿Cómo se dice 'hola' en inglés?",
                "opciones": ["Hello", "Goodbye", "Please"],
                "respuesta_correcta": "Hello",
            },
            {
                "enunciado": "¿Cómo se dice 'buenos días' en inglés?",
                "opciones": ["Good night", "Good morning", "Good bye"],
                "respuesta_correcta": "Good morning",
            },
            {
                "enunciado": "¿Qué número es 'five' en español?",
                "opciones": ["Tres", "Cinco", "Ocho"],
                "respuesta_correcta": "Cinco",
            },
            {
                "enunciado": "¿Cómo se escribe el número 10 en inglés?",
                "opciones": ["Two", "Ten", "Twelve"],
                "respuesta_correcta": "Ten",
            },
            {
                "enunciado": "¿Cómo se dice 'gracias' en inglés?",
                "opciones": ["Sorry", "Welcome", "Thank you"],
                "respuesta_correcta": "Thank you",
            },
        ],
    },
    {
        "titulo": "Colors and Animals",
        "descripcion": "Vocabulario de colores primarios y animales comunes en inglés.",
        "orden": 2,
        "preguntas": [
            {
                "enunciado": "¿Cómo se dice 'rojo' en inglés?",
                "opciones": ["Blue", "Red", "Green"],
                "respuesta_correcta": "Red",
            },
            {
                "enunciado": "¿Qué color es 'yellow' en español?",
                "opciones": ["Amarillo", "Morado", "Negro"],
                "respuesta_correcta": "Amarillo",
            },
            {
                "enunciado": "¿Cómo se dice 'perro' en inglés?",
                "opciones": ["Cat", "Dog", "Bird"],
                "respuesta_correcta": "Dog",
            },
            {
                "enunciado": "¿Qué animal es 'cat' en español?",
                "opciones": ["Pez", "Gato", "Conejo"],
                "respuesta_correcta": "Gato",
            },
            {
                "enunciado": "¿Cómo se dice 'azul' en inglés?",
                "opciones": ["Blue", "Orange", "White"],
                "respuesta_correcta": "Blue",
            },
        ],
    },
    {
        "titulo": "Family and Home",
        "descripcion": "Miembros de la familia y objetos cotidianos del hogar en inglés.",
        "orden": 3,
        "preguntas": [
            {
                "enunciado": "¿Cómo se dice 'madre' o 'mamá' en inglés?",
                "opciones": ["Father", "Mother", "Sister"],
                "respuesta_correcta": "Mother",
            },
            {
                "enunciado": "¿Quién es 'brother' en la familia?",
                "opciones": ["Abuelo", "Hermano", "Tío"],
                "respuesta_correcta": "Hermano",
            },
            {
                "enunciado": "¿Cómo se dice 'casa' en inglés?",
                "opciones": ["School", "House", "Park"],
                "respuesta_correcta": "House",
            },
            {
                "enunciado": "¿Qué objeto del hogar es 'table' en español?",
                "opciones": ["Silla", "Mesa", "Cama"],
                "respuesta_correcta": "Mesa",
            },
            {
                "enunciado": "¿Cómo se dice 'puerta' en inglés?",
                "opciones": ["Window", "Door", "Book"],
                "respuesta_correcta": "Door",
            },
        ],
    },
]


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta una clase, tres niños ficticios y tres actividades si la base está vacía."""
    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Inglés 1° A", codigo="ING101")
    sesion.add(clase)
    sesion.flush()

    ninos = [
        Nino(alias="Colibrí Veloz", avatar="colibri", clase_id=clase.id),
        Nino(alias="Búho Sabio", avatar="buho", clase_id=clase.id),
        Nino(alias="Delfín Alegre", avatar="delfin", clase_id=clase.id),
    ]
    for nino in ninos:
        sesion.add(nino)

    for datos_actividad in ACTIVIDADES_INICIALES:
        actividad = Actividad(
            titulo=datos_actividad["titulo"],
            descripcion=datos_actividad["descripcion"],
            orden=datos_actividad["orden"],
        )
        sesion.add(actividad)
        sesion.flush()

        for datos_pregunta in datos_actividad["preguntas"]:
            sesion.add(
                Pregunta(
                    enunciado=datos_pregunta["enunciado"],
                    opciones=datos_pregunta["opciones"],
                    respuesta_correcta=datos_pregunta["respuesta_correcta"],
                    actividad_id=actividad.id,
                )
            )

    sesion.commit()


def cargar_docente_inicial(sesion: Session) -> None:
    """Crea el usuario docente inicial si DOCENTE_CONTRASENA está definida y no hay docentes."""
    contrasena = os.getenv("DOCENTE_CONTRASENA")
    if not contrasena:
        return
    if sesion.exec(select(Docente)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
