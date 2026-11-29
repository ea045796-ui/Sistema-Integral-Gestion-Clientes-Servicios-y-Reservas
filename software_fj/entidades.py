"""Entidades y clientes del sistema."""
from abc import ABC, abstractmethod
import re
from .excepciones import lanzar_error
from .utilidades import registrar_evento

class Entidad(ABC):
    """Clase abstracta base para las entidades generales del sistema."""

    def __init__(self, identificacion, nombre):
        if not isinstance(identificacion, str) or not identificacion.strip():
            lanzar_error("La identificacion es obligatoria.")

        if not isinstance(nombre, str) or not nombre.strip():
            lanzar_error("El nombre es obligatorio.")

        self._identificacion = identificacion.strip()
        self._nombre = nombre.strip()

        registrar_evento(
            f"Entidad creada: {self._nombre} ({self._identificacion})."
        )

    @property
    def identificacion(self):
        return self._identificacion

    @property
    def nombre(self):
        return self._nombre

    @abstractmethod
    def describir(self):
        """Devuelve una descripcion textual de la entidad."""


class Cliente(Entidad):
    """Cliente con datos personales encapsulados y validados."""

    def __init__(self, identificacion, nombre, correo, telefono):
        super().__init__(identificacion, nombre)

        self.__correo = None
        self.__telefono = None

        self.correo = correo
        self.telefono = telefono

        registrar_evento(f"Cliente registrado: {self.nombre}.")

    @property
    def correo(self):
        return self.__correo

    @correo.setter
    def correo(self, nuevo_correo):
        if not isinstance(nuevo_correo, str):
            lanzar_error("El correo debe ser texto.")

        nuevo_correo = nuevo_correo.strip()

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", nuevo_correo):
            lanzar_error("El correo electronico no es valido.")

        self.__correo = nuevo_correo

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, nuevo_telefono):
        if not isinstance(nuevo_telefono, str):
            lanzar_error("El telefono debe ser texto.")

        nuevo_telefono = nuevo_telefono.strip()

        if not re.fullmatch(r"\d{7,15}", nuevo_telefono):
            lanzar_error("El telefono debe tener entre 7 y 15 digitos.")

        self.__telefono = nuevo_telefono

    def describir(self):
        return (
            f"Cliente: {self.nombre}\n"
            f"Identificacion: {self.identificacion}\n"
            f"Correo: {self.correo}\n"
            f"Telefono: {self.telefono}"
        )
