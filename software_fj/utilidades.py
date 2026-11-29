"""Funciones auxiliares, fechas y registros del sistema."""
from datetime import datetime, timedelta
import logging

logging.basicConfig(
    filename="sistema.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
    force=True
)
logger = logging.getLogger("SistemaSoftwareFJ")

def registrar_evento(mensaje):
    """Registra un evento informativo en el archivo de logs."""
    logger.info(mensaje)

def registrar_error(mensaje):
    """Registra un error en el archivo de logs."""
    logger.error(mensaje)

def a_entero(texto, campo):
    """Convierte texto a entero; si falta o es invalido lanza ErrorValidacion."""
    from .excepciones import lanzar_error, ErrorParametroFaltante, ErrorValidacion
    if texto is None or str(texto).strip() == "":
        lanzar_error(f"Falta el parametro obligatorio: {campo}.", ErrorParametroFaltante)
    try:
        return int(str(texto).strip())
    except ValueError as error:
        registrar_error(f"Valor no entero en {campo}: {texto!r}")
        raise ErrorValidacion(
            f"{campo} debe ser un numero entero."
        ) from error

def a_decimal(texto, campo):
    """Convierte texto a decimal; si falta o es invalido lanza ErrorValidacion."""
    from .excepciones import lanzar_error, ErrorParametroFaltante, ErrorValidacion
    if texto is None or str(texto).strip() == "":
        lanzar_error(f"Falta el parametro obligatorio: {campo}.", ErrorParametroFaltante)
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError as error:
        registrar_error(f"Valor no numerico en {campo}: {texto!r}")
        raise ErrorValidacion(
            f"{campo} debe ser un numero."
        ) from error

def fecha_futura(dias):
    """Devuelve una fecha DD/MM/AAAA dentro de 'dias' dias (para pruebas y demo)."""
    return (datetime.now() + timedelta(days=dias)).strftime("%d/%m/%Y")
