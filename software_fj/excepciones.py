"""Jerarquia de excepciones personalizadas."""
from .utilidades import registrar_error

class ErrorSoftwareFJ(Exception):
    """Excepcion base de todos los errores controlados del sistema."""

class ErrorValidacion(ErrorSoftwareFJ):
    """Dato con formato o valor invalido (correo, telefono, tarifa, duracion...)."""

class ErrorParametroFaltante(ErrorSoftwareFJ):
    """Falta un parametro obligatorio (capacidad, cantidad, modalidad...)."""

class ErrorFecha(ErrorSoftwareFJ):
    """Fecha con formato incorrecto o en el pasado."""

class ErrorCalculo(ErrorSoftwareFJ):
    """Valores invalidos para calcular costos (subtotal, impuesto, descuento...)."""

class ErrorServicioNoDisponible(ErrorSoftwareFJ):
    """El servicio esta marcado como no disponible."""

class ErrorConflictoReserva(ErrorSoftwareFJ):
    """El servicio ya esta reservado en esa fecha."""

class ErrorEstadoReserva(ErrorSoftwareFJ):
    """Operacion no permitida para el estado actual de la reserva."""

class ErrorDuplicado(ErrorSoftwareFJ):
    """Ya existe un cliente, servicio o reserva con esa identificacion."""

class ErrorNoEncontrado(ErrorSoftwareFJ):
    """No se encontro el cliente, servicio o reserva solicitado."""


def lanzar_error(mensaje, tipo=ErrorValidacion):
    """Registra el error en el log (con su tipo) y lanza la excepcion indicada."""
    registrar_error(f"{tipo.__name__}: {mensaje}")
    raise tipo(mensaje)
