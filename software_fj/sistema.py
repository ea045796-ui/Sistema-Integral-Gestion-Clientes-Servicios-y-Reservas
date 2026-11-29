"""Gestor principal de clientes, servicios y reservas."""
from .entidades import Cliente
from .servicios import Servicio
from .reservas import Reserva
from .excepciones import ErrorDuplicado, ErrorNoEncontrado, ErrorConflictoReserva, ErrorSoftwareFJ, ErrorValidacion, lanzar_error
from .utilidades import registrar_evento, registrar_error

class SistemaGestion:
    """Administra las listas internas de clientes, servicios y reservas."""

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []
        registrar_evento("Sistema de gestion inicializado.")

    # ---------------- Clientes ----------------

    def registrar_cliente(self, cliente):
        """Registra un cliente (try/except/else/finally)."""
        try:
            if not isinstance(cliente, Cliente):
                raise ErrorValidacion("Solo se pueden registrar objetos Cliente.")

            if any(c.identificacion == cliente.identificacion
                   for c in self.clientes):
                raise ErrorDuplicado("Ya existe un cliente con esa identificacion.")

            self.clientes.append(cliente)

        except ErrorSoftwareFJ as error:
            registrar_error(f"Error al registrar cliente: {error}")
            raise type(error)(
                f"No fue posible registrar el cliente: {error}"
            ) from error

        else:
            registrar_evento(f"Cliente agregado: {cliente.nombre}.")
            return cliente

        finally:
            registrar_evento("Finalizo el intento de registro de cliente.")

    def registrar_cliente_seguro(self, cliente):
        """Encadena una excepcion de alto nivel sobre la original."""
        try:
            return self.registrar_cliente(cliente)

        except ErrorSoftwareFJ as error:
            registrar_error("Se produjo un error al intentar registrar un cliente.")
            raise ErrorValidacion(
                "Error controlado durante el registro del cliente."
            ) from error

    # ---------------- Servicios ----------------

    def registrar_servicio(self, servicio):
        if not isinstance(servicio, Servicio):
            lanzar_error("Solo se pueden registrar objetos Servicio.")

        if any(s.identificacion == servicio.identificacion
               for s in self.servicios):
            lanzar_error("Ya existe un servicio con esa identificacion.", ErrorDuplicado)

        self.servicios.append(servicio)
        registrar_evento(f"Servicio agregado: {servicio.nombre}.")
        return servicio

    # ---------------- Reservas ----------------

    def registrar_reserva(self, reserva):
        if not isinstance(reserva, Reserva):
            lanzar_error("Solo se pueden registrar objetos Reserva.")

        if any(r.identificacion == reserva.identificacion
               for r in self.reservas):
            lanzar_error("Ya existe una reserva con esa identificacion.", ErrorDuplicado)

        if reserva.servicio.EXCLUSIVO:
            for otra in self.reservas:
                if (otra.servicio.identificacion == reserva.servicio.identificacion
                        and otra.fecha == reserva.fecha
                        and otra.estado != "Cancelada"):
                    lanzar_error(
                        f"El servicio '{reserva.servicio.nombre}' ya esta "
                        f"reservado el {reserva.fecha}.",
                        ErrorConflictoReserva
                    )

        self.reservas.append(reserva)
        registrar_evento(f"Reserva agregada: {reserva.identificacion}.")
        return reserva

    # ---------------- Consultas ----------------

    def consultar_clientes(self):
        return self.clientes.copy()

    def consultar_servicios(self):
        return self.servicios.copy()

    def consultar_reservas(self):
        return self.reservas.copy()

    def buscar_cliente(self, identificacion):
        for cliente in self.clientes:
            if cliente.identificacion == identificacion:
                return cliente
        lanzar_error("No se encontro el cliente solicitado.", ErrorNoEncontrado)

    def buscar_servicio(self, identificacion):
        for servicio in self.servicios:
            if servicio.identificacion == identificacion:
                return servicio
        lanzar_error("No se encontro el servicio solicitado.", ErrorNoEncontrado)

    def buscar_reserva(self, identificacion):
        for reserva in self.reservas:
            if reserva.identificacion == identificacion:
                return reserva
        lanzar_error("No se encontro la reserva solicitada.", ErrorNoEncontrado)

    def mostrar_resumen(self):
        confirmadas = sum(1 for r in self.reservas if r.estado == "Confirmada")
        procesadas = sum(1 for r in self.reservas if r.estado == "Procesada")
        canceladas = sum(1 for r in self.reservas if r.estado == "Cancelada")
        pendientes = sum(1 for r in self.reservas if r.estado == "Pendiente")
        return (
            f"Clientes registrados: {len(self.clientes)}\n"
            f"Servicios registrados: {len(self.servicios)}\n"
            f"Reservas registradas: {len(self.reservas)}\n"
            f"  - Pendientes: {pendientes}\n"
            f"  - Confirmadas: {confirmadas}\n"
            f"  - Procesadas: {procesadas}\n"
            f"  - Canceladas: {canceladas}"
        )
