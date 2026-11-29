"""Administracion del ciclo de vida de las reservas."""
from datetime import datetime
from .entidades import Cliente
from .servicios import Servicio
from .excepciones import (ErrorFecha, ErrorEstadoReserva, ErrorSoftwareFJ, lanzar_error)
from .utilidades import registrar_evento, registrar_error

class Reserva:
    """Integra cliente, servicio, fecha, duracion y estado."""

    def __init__(self, identificacion, cliente, servicio,
                 fecha, duracion, **parametros):

        if not isinstance(identificacion, str) or not identificacion.strip():
            lanzar_error("La identificacion de la reserva es obligatoria.")

        if not isinstance(cliente, Cliente):
            lanzar_error("La reserva necesita un cliente valido.")

        if not isinstance(servicio, Servicio):
            lanzar_error("La reserva necesita un servicio valido.")

        if not isinstance(fecha, str) or not fecha.strip():
            lanzar_error("La fecha de la reserva es obligatoria.", ErrorFecha)

        try:
            fecha_dt = datetime.strptime(fecha.strip(), "%d/%m/%Y")
        except ValueError as error:
            registrar_error(f"Fecha incorrecta: {error}")
            raise ErrorFecha(
                "La fecha debe tener el formato DD/MM/AAAA."
            ) from error

        if fecha_dt.date() < datetime.now().date():
            lanzar_error("La fecha de la reserva no puede estar en el pasado.", ErrorFecha)

        servicio.validar_disponibilidad()
        servicio.validar_parametros(duracion, **parametros)

        self.identificacion = identificacion.strip()
        self.cliente = cliente
        self.servicio = servicio
        self.fecha = fecha.strip()
        self.duracion = duracion
        self.parametros = parametros
        self.estado = "Pendiente"
        self.costo = None

        registrar_evento(f"Reserva creada: {self.identificacion}.")

    def confirmar(self):
        """Pendiente -> Confirmada."""
        if self.estado != "Pendiente":
            lanzar_error("Solo se pueden confirmar reservas pendientes.", ErrorEstadoReserva)

        self.estado = "Confirmada"
        registrar_evento(f"Reserva confirmada: {self.identificacion}.")
        return self.estado

    def cancelar(self):
        """Pendiente/Confirmada -> Cancelada."""
        if self.estado in ("Cancelada", "Procesada"):
            lanzar_error("No se puede cancelar esta reserva.", ErrorEstadoReserva)

        self.estado = "Cancelada"
        registrar_evento(f"Reserva cancelada: {self.identificacion}.")
        return self.estado

    def procesar(self, impuesto=0, descuento=0, recargo=0):
        """Confirmada -> Procesada, calculando el costo (try/except/else/finally)."""
        if self.estado != "Confirmada":
            lanzar_error("La reserva debe estar confirmada para procesarse.", ErrorEstadoReserva)

        try:
            self.servicio.validar_disponibilidad()
            costo = self.servicio.calcular_costo(
                self.duracion,
                impuesto=impuesto,
                descuento=descuento,
                recargo=recargo,
                **self.parametros
            )

        except ErrorSoftwareFJ as error:
            registrar_error(
                f"Error al procesar reserva {self.identificacion}: {error}"
            )
            raise

        else:
            self.costo = costo
            self.estado = "Procesada"
            registrar_evento(f"Reserva procesada: {self.identificacion}.")
            return self.costo

        finally:
            registrar_evento(
                f"Finalizo intento de procesamiento: {self.identificacion}."
            )

    def describir(self):
        return (
            f"Reserva: {self.identificacion}\n"
            f"Cliente: {self.cliente.nombre}\n"
            f"Servicio: {self.servicio.nombre}\n"
            f"Fecha: {self.fecha}\n"
            f"Duracion: {self.duracion}\n"
            f"Estado: {self.estado}\n"
            f"Costo: {self.costo}"
        )
