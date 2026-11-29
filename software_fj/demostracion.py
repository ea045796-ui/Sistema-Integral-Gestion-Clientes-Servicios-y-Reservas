"""Demostracion de operaciones del sistema."""
from .entidades import Cliente
from .servicios import ReservaSala, AlquilerEquipo, Asesoria
from .reservas import Reserva
from .sistema import SistemaGestion
from .excepciones import ErrorSoftwareFJ
from .utilidades import fecha_futura, registrar_evento, registrar_error, logger

def ejecutar_operacion(numero, descripcion, funcion):
    """Ejecuta una operacion sin que un error detenga el programa."""
    print(f"\nOperacion {numero}: {descripcion}")

    try:
        resultado = funcion()

    except ErrorSoftwareFJ as error:
        print(f"  Resultado controlado [{type(error).__name__}]: {error}")
        registrar_error(f"Operacion {numero}: {error}")

    except Exception as error:
        print(f"  Error inesperado: {error}")
        logger.exception(f"Error inesperado en operacion {numero}.")

    else:
        print(f"  Resultado: {resultado}")

    finally:
        registrar_evento(f"Finalizo la operacion {numero}: {descripcion}.")


def ejecutar_demostracion():
    """Simula operaciones validas e invalidas sin detener el programa."""
    sistema = SistemaGestion()

    print("\n" + "=" * 60)
    print("SISTEMA INTEGRAL DE GESTION - SOFTWARE FJ")
    print("=" * 60)

    fecha1, fecha2 = fecha_futura(15), fecha_futura(16)

    def crear_y_cancelar_reserva():
        reserva = Reserva("R02", sistema.buscar_cliente("1001"),
                          sistema.buscar_servicio("S02"),
                          fecha2, 2, cantidad=2)
        sistema.registrar_reserva(reserva)
        return reserva.cancelar()

    def reserva_con_servicio_no_disponible():
        servicio = sistema.buscar_servicio("S03")
        servicio.cambiar_disponibilidad(False)
        try:
            return Reserva("R03", sistema.buscar_cliente("1001"), servicio,
                           fecha1, 1, modalidad="virtual")
        finally:
            servicio.cambiar_disponibilidad(True)

    ejecutar_operacion(1, "Registro de cliente valido",
        lambda: sistema.registrar_cliente(
            Cliente("1001", "Carlos Perez", "carlos@gmail.com", "3001234567")
        ).nombre)

    ejecutar_operacion(2, "Registro de cliente con correo invalido",
        lambda: Cliente("1002", "Ana Ruiz", "correo_invalido", "3001234567"))

    ejecutar_operacion(3, "Registro de cliente duplicado",
        lambda: sistema.registrar_cliente(
            Cliente("1001", "Carlos Perez", "carlos@gmail.com", "3001234567")
        ))

    ejecutar_operacion(4, "Creacion de sala de reuniones",
        lambda: sistema.registrar_servicio(
            ReservaSala("S01", "Sala de reuniones", 50000)).nombre)

    ejecutar_operacion(5, "Creacion de alquiler de equipo",
        lambda: sistema.registrar_servicio(
            AlquilerEquipo("S02", "Computador portatil", 15000)).nombre)

    ejecutar_operacion(6, "Creacion de asesoria",
        lambda: sistema.registrar_servicio(
            Asesoria("S03", "Asesoria de software", 80000)).nombre)

    ejecutar_operacion(7, "Intento de crear servicio con tarifa incorrecta",
        lambda: ReservaSala("S04", "Sala incorrecta", -5000))

    ejecutar_operacion(8, "Registro de una reserva valida",
        lambda: sistema.registrar_reserva(
            Reserva("R01", sistema.buscar_cliente("1001"),
                    sistema.buscar_servicio("S01"), fecha1, 2, capacidad=10)
        ).identificacion)

    ejecutar_operacion(9, "Confirmacion de reserva",
        lambda: sistema.buscar_reserva("R01").confirmar())

    ejecutar_operacion(10, "Procesamiento de reserva con IVA 19%",
        lambda: sistema.buscar_reserva("R01").procesar(impuesto=0.19))

    ejecutar_operacion(11, "Creacion y cancelacion de otra reserva",
        crear_y_cancelar_reserva)

    ejecutar_operacion(12, "Intento de procesar una reserva cancelada",
        lambda: sistema.buscar_reserva("R02").procesar())

    ejecutar_operacion(13, "Reserva de un servicio no disponible",
        reserva_con_servicio_no_disponible)

    ejecutar_operacion(14, "Reserva con fecha en el pasado",
        lambda: Reserva("R04", sistema.buscar_cliente("1001"),
                        sistema.buscar_servicio("S01"),
                        "01/01/2020", 2, capacidad=10))

    ejecutar_operacion(15, "Reserva con parametro faltante (sin capacidad)",
        lambda: Reserva("R05", sistema.buscar_cliente("1001"),
                        sistema.buscar_servicio("S01"), fecha2, 2))

    ejecutar_operacion(16, "Reserva de sala ya ocupada en la misma fecha",
        lambda: sistema.registrar_reserva(
            Reserva("R06", sistema.buscar_cliente("1001"),
                    sistema.buscar_servicio("S01"), fecha1, 1, capacidad=4)
        ))

    ejecutar_operacion(17, "Validacion de error y excepcion encadenada",
        lambda: sistema.registrar_cliente_seguro("dato incorrecto"))

    print("\nRESUMEN DE LA DEMOSTRACION")
    print(sistema.mostrar_resumen())

    return sistema
