"""Pruebas automatizadas del sistema."""
import unittest
from .entidades import Cliente
from .servicios import ReservaSala, AlquilerEquipo, Asesoria
from .reservas import Reserva
from .sistema import SistemaGestion
from .calculadora import CalculadoraCostos
from .utilidades import fecha_futura, a_entero
from .excepciones import (ErrorValidacion, ErrorCalculo, ErrorEstadoReserva, ErrorParametroFaltante, ErrorServicioNoDisponible, ErrorFecha, ErrorConflictoReserva, ErrorDuplicado, ErrorSoftwareFJ, ErrorNoEncontrado)

class PruebasSistemaSoftwareFJ(unittest.TestCase):

    def crear_cliente(self, identificacion="1001"):
        return Cliente(identificacion, "Carlos Perez",
                       "carlos@gmail.com", "3001234567")

    def crear_sala(self):
        return ReservaSala("S01", "Sala de reuniones", 50000)

    def crear_equipo(self):
        return AlquilerEquipo("S02", "Computador portatil", 15000)

    def crear_asesoria(self):
        return Asesoria("S03", "Asesoria de software", 80000)

    def crear_reserva(self, codigo, fecha=None):
        return Reserva(codigo, self.crear_cliente(), self.crear_sala(),
                       fecha or fecha_futura(10), 2, capacidad=10)

    def test_01_registro_cliente_valido(self):
        self.assertEqual(self.crear_cliente().nombre, "Carlos Perez")

    def test_02_correo_invalido(self):
        with self.assertRaises(ErrorValidacion):
            Cliente("1002", "Ana Ruiz", "correo_invalido", "3001234567")

    def test_03_telefono_invalido(self):
        with self.assertRaises(ErrorValidacion):
            Cliente("1003", "Ana Ruiz", "ana@gmail.com", "abc123")

    def test_04_creacion_tres_servicios(self):
        self.assertIsInstance(self.crear_sala(), ReservaSala)
        self.assertIsInstance(self.crear_equipo(), AlquilerEquipo)
        self.assertIsInstance(self.crear_asesoria(), Asesoria)

    def test_05_calculo_costos_de_servicios(self):
        self.assertEqual(self.crear_sala().calcular_costo(2, capacidad=10), 100000)
        self.assertEqual(self.crear_equipo().calcular_costo(2, cantidad=2), 60000)
        self.assertEqual(
            self.crear_asesoria().calcular_costo(2, modalidad="virtual"), 160000
        )

    def test_06_duracion_incorrecta(self):
        with self.assertRaises(ErrorValidacion):
            self.crear_sala().calcular_costo(-2, capacidad=10)

    def test_07_cantidad_incorrecta(self):
        with self.assertRaises(ErrorValidacion):
            self.crear_equipo().calcular_costo(2, cantidad=0)

    def test_08_modalidad_incorrecta(self):
        with self.assertRaises(ErrorValidacion):
            self.crear_asesoria().calcular_costo(2, modalidad="incorrecta")

    def test_09_tarifa_incorrecta(self):
        with self.assertRaises(ErrorValidacion):
            ReservaSala("S10", "Sala", -5000)

    def test_10_impuesto_incorrecto(self):
        with self.assertRaises(ErrorCalculo):
            CalculadoraCostos.calcular(100000, impuesto=1.5)

    def test_11_calculo_basico(self):
        self.assertEqual(CalculadoraCostos.calcular_basico(100000), 100000)

    def test_12_calculo_con_impuesto(self):
        self.assertEqual(
            CalculadoraCostos.calcular_con_impuesto(100000, 0.19), 119000
        )

    def test_13_calculo_con_descuento(self):
        self.assertEqual(
            CalculadoraCostos.calcular_con_descuento(100000, 0.10), 90000
        )

    def test_14_calculo_con_impuesto_y_descuento(self):
        self.assertEqual(
            CalculadoraCostos.calcular(100000, impuesto=0.19, descuento=0.10),
            107100
        )

    def test_15_calculo_con_recargo(self):
        self.assertEqual(CalculadoraCostos.calcular(100000, recargo=0.05), 105000)

    def test_16_calculo_con_todos_los_parametros(self):
        self.assertEqual(
            CalculadoraCostos.calcular_completo(
                200000, impuesto=0.19, descuento=0.10, recargo=0.05
            ),
            224910
        )

    def test_17_descuento_incorrecto(self):
        with self.assertRaises(ErrorCalculo):
            CalculadoraCostos.calcular(100000, descuento=2)

    def test_18_subtotal_negativo(self):
        with self.assertRaises(ErrorCalculo):
            CalculadoraCostos.calcular(-1000)

    def test_19_parametro_no_numerico(self):
        with self.assertRaises(ErrorCalculo):
            CalculadoraCostos.calcular("incorrecto")

    def test_20_capacidad_incorrecta(self):
        with self.assertRaises(ErrorValidacion):
            self.crear_sala().calcular_costo(2, capacidad=0)

    def test_21_crear_reserva(self):
        self.assertEqual(self.crear_reserva("R01").estado, "Pendiente")

    def test_22_confirmar_reserva(self):
        reserva = self.crear_reserva("R02")
        reserva.confirmar()
        self.assertEqual(reserva.estado, "Confirmada")

    def test_23_cancelar_reserva(self):
        reserva = self.crear_reserva("R03")
        reserva.cancelar()
        self.assertEqual(reserva.estado, "Cancelada")

    def test_24_procesar_reserva(self):
        reserva = self.crear_reserva("R04")
        reserva.confirmar()
        total = reserva.procesar(impuesto=0.19)
        self.assertEqual(total, 119000)
        self.assertEqual(reserva.estado, "Procesada")

    def test_25_reserva_sin_confirmar(self):
        with self.assertRaises(ErrorEstadoReserva):
            self.crear_reserva("R05").procesar()

    # ----- Pruebas nuevas -----

    def test_26_parametro_faltante(self):
        with self.assertRaises(ErrorParametroFaltante) as contexto:
            self.crear_sala().calcular_costo(2)
        self.assertIn("capacidad", str(contexto.exception))

    def test_27_servicio_no_disponible(self):
        sala = self.crear_sala()
        sala.cambiar_disponibilidad(False)
        with self.assertRaises(ErrorServicioNoDisponible):
            Reserva("R06", self.crear_cliente(), sala,
                    fecha_futura(10), 2, capacidad=10)

    def test_28_fecha_pasada(self):
        with self.assertRaises(ErrorFecha):
            self.crear_reserva("R07", fecha="01/01/2020")

    def test_29_formato_fecha_incorrecto(self):
        with self.assertRaises(ErrorFecha):
            self.crear_reserva("R08", fecha="2026-12-01")

    def test_30_cancelar_reserva_procesada(self):
        reserva = self.crear_reserva("R09")
        reserva.confirmar()
        reserva.procesar()
        with self.assertRaises(ErrorEstadoReserva):
            reserva.cancelar()

    def test_31_conflicto_misma_sala_misma_fecha(self):
        sistema = SistemaGestion()
        sala = self.crear_sala()
        cliente = self.crear_cliente()
        fecha = fecha_futura(12)
        sistema.registrar_reserva(
            Reserva("R10", cliente, sala, fecha, 2, capacidad=5)
        )
        with self.assertRaises(ErrorConflictoReserva):
            sistema.registrar_reserva(
                Reserva("R11", cliente, sala, fecha, 1, capacidad=5)
            )

    def test_32_cliente_duplicado(self):
        sistema = SistemaGestion()
        sistema.registrar_cliente(self.crear_cliente())
        with self.assertRaises(ErrorDuplicado):
            sistema.registrar_cliente(self.crear_cliente())

    def test_33_excepcion_encadenada(self):
        sistema = SistemaGestion()
        with self.assertRaises(ErrorValidacion) as contexto:
            sistema.registrar_cliente_seguro("dato incorrecto")
        self.assertIsInstance(contexto.exception.__cause__, ErrorValidacion)

    def test_34_calculo_variable(self):
        self.assertEqual(CalculadoraCostos.calcular_variable(100000), 100000)
        self.assertEqual(CalculadoraCostos.calcular_variable(100000, 0.19), 119000)
        with self.assertRaises(ErrorCalculo):
            CalculadoraCostos.calcular_variable(100000, 0, 0, 0, 0)

    def test_35_conversion_entero_invalido(self):
        with self.assertRaises(ErrorParametroFaltante):
            a_entero("", "La capacidad")
        with self.assertRaises(ErrorValidacion):
            a_entero("abc", "La capacidad")

    def test_37_jerarquia_de_excepciones(self):
        tipos = (ErrorValidacion, ErrorParametroFaltante, ErrorFecha,
                 ErrorCalculo, ErrorServicioNoDisponible,
                 ErrorConflictoReserva, ErrorEstadoReserva,
                 ErrorDuplicado, ErrorNoEncontrado)
        for tipo in tipos:
            self.assertTrue(issubclass(tipo, ErrorSoftwareFJ))

    def test_38_reserva_no_encontrada(self):
        with self.assertRaises(ErrorNoEncontrado):
            SistemaGestion().buscar_reserva("X99")

    def test_36_asesoria_presencial_con_recargo(self):
        self.assertEqual(
            self.crear_asesoria().calcular_costo(1, modalidad="presencial"),
            95000
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
