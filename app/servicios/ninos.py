"""Lógica de negocio para la entrada de niños por código de clase."""

from sqlmodel import Session, select

from app.esquemas import NinoSalida
from app.modelos import Clase, Nino


def listar_ninos_de_clase(sesion: Session, codigo: str) -> list[NinoSalida] | None:
    """Devuelve los niños de una clase ordenados por id, o None si el código no existe."""
    codigo_normalizado = codigo.strip().upper()
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()
    if clase is None:
        return None

    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
    ).all()
    return [NinoSalida.model_validate(nino) for nino in ninos]


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> NinoSalida | None:
    """Actualiza el avatar del niño si pertenece a la clase indicada."""
    codigo_normalizado = codigo.strip().upper()
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()
    if clase is None:
        return None

    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None

    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return NinoSalida.model_validate(nino)
