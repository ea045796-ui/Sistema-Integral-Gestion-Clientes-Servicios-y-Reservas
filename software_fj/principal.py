"""Punto unico de entrada para ejecutar el sistema completo."""
import unittest
from .pruebas import PruebasSistemaSoftwareFJ
from .demostracion import ejecutar_demostracion
from .interfaz import AplicacionSoftwareFJ, TKINTER_DISPONIBLE
from .utilidades import registrar_error


def iniciar_programa():
    sistema = ejecutar_demostracion()
    print("\n" + "=" * 60)
    print("EJECUCION DE LAS PRUEBAS AUTOMATIZADAS")
    print("=" * 60)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PruebasSistemaSoftwareFJ)
    resultado = unittest.TextTestRunner(verbosity=2).run(suite)
    if resultado.wasSuccessful():
        print("\nTodas las pruebas finalizaron correctamente.")
    else:
        print("\nSe encontraron pruebas con errores.")
    print("\nIniciando la ventana del sistema...")
    if not TKINTER_DISPONIBLE:
        print("tkinter no esta instalado: el sistema se ejecuto por consola.")
        return
    try:
        import tkinter as tk
        ventana = tk.Tk()
        AplicacionSoftwareFJ(ventana, sistema)
        ventana.mainloop()
    except tk.TclError as error:
        registrar_error(f"No fue posible abrir la ventana grafica: {error}")
        print("\nNo fue posible abrir la ventana grafica.")
        print("Ejecute el programa en un computador con escritorio.")
        print(f"Detalle: {error}")


if __name__ == "__main__":
    iniciar_programa()
