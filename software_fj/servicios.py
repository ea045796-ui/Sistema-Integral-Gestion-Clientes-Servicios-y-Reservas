"""Servicios concretos y clase abstracta Servicio."""
from abc import abstractmethod
from .entidades import Entidad
from .calculadora import CalculadoraCostos
from .excepciones import (lanzar_error, ErrorParametroFaltante, ErrorServicioNoDisponible)
from .utilidades import registrar_evento

class Servicio(Entidad):
    """
    Clase abstracta de servicios. Las subclases sobrescriben
    validar_parametros, calcular_costo y describir (polimorfismo).
    """

    # Si es True, el servicio no se puede reservar dos veces en la misma fecha.
    EXCLUSIVO = False

    def __init__(self, identificacion, nombre, tarifa):
        super().__init__(identificacion, nombre)

        if isinstance(tarifa, bool) or not isinstance(tarifa, (int, float)):
            lanzar_error("La tarifa debe ser numerica.")

        if tarifa <= 0:
            lanzar_error("La tarifa debe ser mayor que cero.")

        self._tarifa = float(tarifa)
        self._disponible = True

    @property
    def tarifa(self):
        return self._tarifa

    @property
    def disponible(self):
        return self._disponible

    def cambiar_disponibilidad(self, disponible):
        """Activa o desactiva el servicio."""
        if not isinstance(disponible, bool):
            lanzar_error("La disponibilidad debe ser verdadero o falso.")

        self._disponible = disponible
        estado = "disponible" if disponible else "no disponible"
        registrar_evento(f"Servicio {self.nombre} ahora esta {estado}.")

    def validar_disponibilidad(self):
        """Lanza error si el servicio no esta disponible."""
        if not self._disponible:
            lanzar_error(f"El servicio '{self.nombre}' no esta disponible.", ErrorServicioNoDisponible)

    def validar_duracion(self, duracion):
        """Valida que la duracion sea numerica y mayor que cero."""
        if isinstance(duracion, bool) or not isinstance(duracion, (int, float)):
            lanzar_error("La duracion debe ser numerica.")

        if duracion <= 0:
            lanzar_error("La duracion debe ser mayor que cero.")

    def exigir_parametro(self, parametros, nombre):
        """Obtiene un parametro obligatorio o lanza error indicando cual falta."""
        if nombre not in parametros or parametros[nombre] is None:
            lanzar_error(f"Falta el parametro obligatorio: {nombre}.", ErrorParametroFaltante)
        return parametros[nombre]

    @abstractmethod
    def validar_parametros(self, duracion, **parametros):
        """Valida duracion y parametros propios del servicio."""

    @abstractmethod
    def calcular_costo(self, duracion, impuesto=0, descuento=0,
                       recargo=0, **parametros):
        """Calcula el costo total del servicio."""

    @abstractmethod
    def describir(self):
        """Describe el servicio."""


class ReservaSala(Servicio):
    """Sala de reuniones: tarifa por hora, requiere capacidad."""

    EXCLUSIVO = True

    def validar_parametros(self, duracion, **parametros):
        self.validar_duracion(duracion)
        capacidad = self.exigir_parametro(parametros, "capacidad")

        if isinstance(capacidad, bool) or not isinstance(capacidad, int):
            lanzar_error("La capacidad debe ser un numero entero.")

        if capacidad <= 0:
            lanzar_error("La capacidad debe ser mayor que cero.")

        return True

    def calcular_costo(self, duracion, impuesto=0, descuento=0,
                       recargo=0, **parametros):
        self.validar_parametros(duracion, **parametros)
        subtotal = self.tarifa * duracion
        return CalculadoraCostos.calcular(subtotal, impuesto, descuento, recargo)

    def describir(self):
        return (
            f"Servicio: Reserva de sala\n"
            f"Nombre: {self.nombre}\n"
            f"Tarifa por hora: ${self.tarifa:,.2f}"
        )


class AlquilerEquipo(Servicio):
    """Alquiler de equipos: tarifa por unidad y hora, requiere cantidad."""

    def validar_parametros(self, duracion, **parametros):
        self.validar_duracion(duracion)
        cantidad = self.exigir_parametro(parametros, "cantidad")

        if isinstance(cantidad, bool) or not isinstance(cantidad, int):
            lanzar_error("La cantidad debe ser un numero entero.")

        if cantidad <= 0:
            lanzar_error("La cantidad debe ser mayor que cero.")

        return True

    def calcular_costo(self, duracion, impuesto=0, descuento=0,
                       recargo=0, **parametros):
        self.validar_parametros(duracion, **parametros)
        subtotal = self.tarifa * duracion * parametros["cantidad"]
        return CalculadoraCostos.calcular(subtotal, impuesto, descuento, recargo)

    def describir(self):
        return (
            f"Servicio: Alquiler de equipos\n"
            f"Equipo: {self.nombre}\n"
            f"Tarifa por unidad y hora: ${self.tarifa:,.2f}"
        )


class Asesoria(Servicio):
    """Asesoria especializada: virtual o presencial (con costo adicional)."""

    EXCLUSIVO = True
    RECARGO_PRESENCIAL = 15000  # valor fijo adicional por asesoria presencial

    def validar_parametros(self, duracion, **parametros):
        self.validar_duracion(duracion)
        modalidad = self.exigir_parametro(parametros, "modalidad")

        if modalidad not in ("virtual", "presencial"):
            lanzar_error("La modalidad debe ser virtual o presencial.")

        return True

    def calcular_costo(self, duracion, impuesto=0, descuento=0,
                       recargo=0, **parametros):
        self.validar_parametros(duracion, **parametros)

        subtotal = self.tarifa * duracion

        if parametros["modalidad"] == "presencial":
            subtotal += self.RECARGO_PRESENCIAL

        return CalculadoraCostos.calcular(subtotal, impuesto, descuento, recargo)

    def describir(self):
        return (
            f"Servicio: Asesoria especializada\n"
            f"Nombre: {self.nombre}\n"
            f"Tarifa por hora: ${self.tarifa:,.2f}\n"
            f"Recargo presencial: ${self.RECARGO_PRESENCIAL:,.2f}"
        )
