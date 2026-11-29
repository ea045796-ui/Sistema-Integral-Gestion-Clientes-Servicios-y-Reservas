"""Calculos y validaciones de costos."""
from .excepciones import ErrorSoftwareFJ, ErrorCalculo, lanzar_error
from .utilidades import registrar_evento, logger

class CalculadoraCostos:
    """
    Calcula costos totales. La sobrecarga se simula con parametros
    opcionales y con variantes del calculo.
    """

    @staticmethod
    def validar_porcentaje(valor, nombre):
        """Valida que un porcentaje sea numerico y este entre 0 y 1."""
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            lanzar_error(f"{nombre} debe ser numerico.", ErrorCalculo)

        if not 0 <= valor <= 1:
            lanzar_error(f"{nombre} debe estar entre 0 y 1.", ErrorCalculo)

    @staticmethod
    def validar_subtotal(subtotal):
        """Valida que el subtotal sea numerico y no negativo."""
        if isinstance(subtotal, bool) or not isinstance(subtotal, (int, float)):
            lanzar_error("El subtotal debe ser numerico.", ErrorCalculo)

        if subtotal < 0:
            lanzar_error("El subtotal no puede ser negativo.", ErrorCalculo)

    @staticmethod
    def calcular(subtotal, impuesto=0, descuento=0, recargo=0):
        """
        Calculo general con parametros opcionales.
        Orden: descuento -> impuesto -> recargo.
        """
        try:
            CalculadoraCostos.validar_subtotal(subtotal)
            CalculadoraCostos.validar_porcentaje(impuesto, "El impuesto")
            CalculadoraCostos.validar_porcentaje(descuento, "El descuento")
            CalculadoraCostos.validar_porcentaje(recargo, "El recargo")

            total = subtotal * (1 - descuento)
            total *= (1 + impuesto)
            total *= (1 + recargo)

            resultado = round(total, 2)
            registrar_evento(f"Calculo exitoso. Total: {resultado}")
            return resultado

        except ErrorSoftwareFJ:
            raise

        except Exception:
            logger.exception("Error inesperado en el calculo.")
            raise

    @staticmethod
    def calcular_basico(subtotal):
        """Variante 1: solo subtotal."""
        registrar_evento("Solicitud de calculo basico.")
        return CalculadoraCostos.calcular(subtotal)

    @staticmethod
    def calcular_con_impuesto(subtotal, impuesto):
        """Variante 2: subtotal + impuesto."""
        registrar_evento("Solicitud de calculo con impuesto.")
        return CalculadoraCostos.calcular(subtotal, impuesto=impuesto)

    @staticmethod
    def calcular_con_descuento(subtotal, descuento):
        """Variante 3: subtotal + descuento."""
        registrar_evento("Solicitud de calculo con descuento.")
        return CalculadoraCostos.calcular(subtotal, descuento=descuento)

    @staticmethod
    def calcular_completo(subtotal, impuesto=0, descuento=0, recargo=0):
        """Variante 4: todos los parametros."""
        registrar_evento("Solicitud de calculo completo.")
        return CalculadoraCostos.calcular(
            subtotal, impuesto=impuesto, descuento=descuento, recargo=recargo
        )

    @staticmethod
    def calcular_variable(subtotal, *ajustes):
        """
        Variante 5 (simula sobrecarga por cantidad de argumentos):
            calcular_variable(s)                  -> basico
            calcular_variable(s, impuesto)        -> con impuesto
            calcular_variable(s, impuesto, desc)  -> con impuesto y descuento
            calcular_variable(s, imp, desc, rec)  -> completo
        """
        if len(ajustes) > 3:
            lanzar_error("Se recibieron demasiados parametros de ajuste.", ErrorCalculo)
        return CalculadoraCostos.calcular(subtotal, *ajustes)
