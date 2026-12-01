"""Funciones criptográficas para derivar y verificar hashes de contraseñas."""

import hashlib
import hmac
import secrets

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 600_000


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_bytes(16).hex()
    clave = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal.encode("utf-8"),
        ITERACIONES,
    ).hex()
    return f"{ALGORITMO}${ITERACIONES}${sal}${clave}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña contra un hash almacenado usando comparación constante."""
    try:
        algoritmo, iteraciones_txt, sal, hash_esperado = hash_guardado.split("$", 3)
        if algoritmo != ALGORITMO:
            return False
        iteraciones = int(iteraciones_txt)
    except ValueError:
        return False

    clave_calculada = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal.encode("utf-8"),
        iteraciones,
    ).hex()
    return hmac.compare_digest(clave_calculada, hash_esperado)
