"""Interfaz grafica Tkinter del sistema."""
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
    TKINTER_DISPONIBLE = True
except ImportError:
    TKINTER_DISPONIBLE = False

from .entidades import Cliente
from .servicios import ReservaSala, AlquilerEquipo, Asesoria
from .reservas import Reserva
from .sistema import SistemaGestion
from .excepciones import ErrorSoftwareFJ, lanzar_error
from .utilidades import a_entero, a_decimal, logger

class AplicacionSoftwareFJ:
    """Ventana principal (tkinter) con pestanas de clientes, servicios,
    reservas y consultas. Todos los errores se muestran y se registran."""

    def __init__(self, ventana, sistema):
        self.ventana = ventana
        self.sistema = sistema

        self.ventana.title("Sistema Integral de Gestion - Software FJ")
        self.ventana.geometry("980x760")
        self.ventana.minsize(850, 600)

        tk.Label(
            self.ventana, text="SISTEMA INTEGRAL DE GESTION",
            font=("Arial", 18, "bold"), bg="#17365D", fg="white", pady=15
        ).pack(fill="x")

        tk.Label(
            self.ventana, text="Clientes, servicios y reservas - Software FJ",
            font=("Arial", 11)
        ).pack(pady=8)

        self.pestanas = ttk.Notebook(self.ventana)
        self.pestanas.pack(fill="both", expand=True, padx=12, pady=10)

        self.pestana_clientes = ttk.Frame(self.pestanas)
        self.pestana_servicios = ttk.Frame(self.pestanas)
        self.pestana_reservas = ttk.Frame(self.pestanas)
        self.pestana_consultas = ttk.Frame(self.pestanas)

        self.pestanas.add(self.pestana_clientes, text="Clientes")
        self.pestanas.add(self.pestana_servicios, text="Servicios")
        self.pestanas.add(self.pestana_reservas, text="Reservas")
        self.pestanas.add(self.pestana_consultas, text="Consultas")

        self.crear_pestana_clientes()
        self.crear_pestana_servicios()
        self.crear_pestana_reservas()
        self.crear_pestana_consultas()

    def mostrar_error(self, titulo, error):
        """Muestra el error al usuario y se asegura de registrarlo en el log."""
        if not isinstance(error, ErrorSoftwareFJ):
            logger.error(f"{titulo}: {error}", exc_info=True)
        messagebox.showerror(titulo, str(error))

    # ---------------- Clientes ----------------

    def crear_pestana_clientes(self):
        marco = ttk.LabelFrame(self.pestana_clientes,
                               text="Registro de clientes", padding=15)
        marco.pack(fill="x", padx=15, pady=15)

        etiquetas = ["Identificacion:", "Nombre completo:",
                     "Correo electronico:", "Telefono:"]
        campos = []
        for fila, texto in enumerate(etiquetas):
            ttk.Label(marco, text=texto).grid(row=fila, column=0,
                                              sticky="w", pady=5)
            entrada = ttk.Entry(marco, width=35)
            entrada.grid(row=fila, column=1, pady=5)
            campos.append(entrada)

        (self.id_cliente, self.nombre_cliente,
         self.correo_cliente, self.telefono_cliente) = campos

        ttk.Button(marco, text="Registrar cliente",
                   command=self.registrar_cliente
                   ).grid(row=4, column=1, pady=12, sticky="w")

        self.lista_clientes = ttk.Treeview(
            self.pestana_clientes,
            columns=("id", "nombre", "correo", "telefono"),
            show="headings", height=10
        )
        for col, texto in (("id", "Identificacion"), ("nombre", "Nombre"),
                           ("correo", "Correo"), ("telefono", "Telefono")):
            self.lista_clientes.heading(col, text=texto)
        self.lista_clientes.pack(fill="both", expand=True, padx=15, pady=10)

        self.actualizar_clientes()

    def registrar_cliente(self):
        try:
            cliente = Cliente(
                self.id_cliente.get(), self.nombre_cliente.get(),
                self.correo_cliente.get(), self.telefono_cliente.get()
            )
            self.sistema.registrar_cliente(cliente)

            messagebox.showinfo("Registro exitoso",
                                "El cliente fue registrado correctamente.")

            for campo in (self.id_cliente, self.nombre_cliente,
                          self.correo_cliente, self.telefono_cliente):
                campo.delete(0, tk.END)

            self.actualizar_clientes()
            self.actualizar_listas_reservas()

        except Exception as error:
            self.mostrar_error("Error de registro", error)

    def actualizar_clientes(self):
        for elemento in self.lista_clientes.get_children():
            self.lista_clientes.delete(elemento)

        for cliente in self.sistema.consultar_clientes():
            self.lista_clientes.insert(
                "", tk.END,
                values=(cliente.identificacion, cliente.nombre,
                        cliente.correo, cliente.telefono)
            )

    # ---------------- Servicios ----------------

    def crear_pestana_servicios(self):
        marco = ttk.LabelFrame(self.pestana_servicios,
                               text="Registro de servicios", padding=15)
        marco.pack(fill="x", padx=15, pady=15)

        ttk.Label(marco, text="Codigo:").grid(row=0, column=0, sticky="w", pady=5)
        self.id_servicio = ttk.Entry(marco, width=30)
        self.id_servicio.grid(row=0, column=1, pady=5)

        ttk.Label(marco, text="Nombre:").grid(row=1, column=0, sticky="w", pady=5)
        self.nombre_servicio = ttk.Entry(marco, width=30)
        self.nombre_servicio.grid(row=1, column=1, pady=5)

        ttk.Label(marco, text="Tarifa:").grid(row=2, column=0, sticky="w", pady=5)
        self.tarifa_servicio = ttk.Entry(marco, width=30)
        self.tarifa_servicio.grid(row=2, column=1, pady=5)

        ttk.Label(marco, text="Tipo de servicio:").grid(
            row=3, column=0, sticky="w", pady=5)
        self.tipo_servicio = ttk.Combobox(
            marco,
            values=["Sala de reuniones", "Alquiler de equipo", "Asesoria"],
            state="readonly", width=27
        )
        self.tipo_servicio.grid(row=3, column=1, pady=5)
        self.tipo_servicio.current(0)

        botones = ttk.Frame(marco)
        botones.grid(row=4, column=1, pady=12, sticky="w")
        ttk.Button(botones, text="Registrar servicio",
                   command=self.registrar_servicio).pack(side="left", padx=3)
        ttk.Button(botones, text="Activar / desactivar seleccionado",
                   command=self.alternar_disponibilidad).pack(side="left", padx=3)

        self.lista_servicios = ttk.Treeview(
            self.pestana_servicios,
            columns=("id", "nombre", "tarifa", "tipo", "disponible"),
            show="headings", height=10
        )
        for col, texto in (("id", "Codigo"), ("nombre", "Servicio"),
                           ("tarifa", "Tarifa"), ("tipo", "Tipo"),
                           ("disponible", "Disponible")):
            self.lista_servicios.heading(col, text=texto)
        self.lista_servicios.pack(fill="both", expand=True, padx=15, pady=10)

        self.actualizar_servicios()

    def registrar_servicio(self):
        try:
            identificacion = self.id_servicio.get()
            nombre = self.nombre_servicio.get()
            tarifa = a_decimal(self.tarifa_servicio.get(), "La tarifa")
            tipo = self.tipo_servicio.get()

            if tipo == "Sala de reuniones":
                servicio = ReservaSala(identificacion, nombre, tarifa)
            elif tipo == "Alquiler de equipo":
                servicio = AlquilerEquipo(identificacion, nombre, tarifa)
            else:
                servicio = Asesoria(identificacion, nombre, tarifa)

            self.sistema.registrar_servicio(servicio)

            messagebox.showinfo("Registro exitoso",
                                "El servicio fue registrado correctamente.")

            for campo in (self.id_servicio, self.nombre_servicio,
                          self.tarifa_servicio):
                campo.delete(0, tk.END)

            self.actualizar_servicios()
            self.actualizar_listas_reservas()

        except Exception as error:
            self.mostrar_error("Error de registro", error)

    def alternar_disponibilidad(self):
        try:
            seleccion = self.lista_servicios.selection()
            if not seleccion:
                lanzar_error("Seleccione un servicio de la lista.")

            codigo = self.lista_servicios.item(seleccion[0], "values")[0]
            servicio = self.sistema.buscar_servicio(str(codigo))
            servicio.cambiar_disponibilidad(not servicio.disponible)
            self.actualizar_servicios()

        except Exception as error:
            self.mostrar_error("Error", error)

    def actualizar_servicios(self):
        for elemento in self.lista_servicios.get_children():
            self.lista_servicios.delete(elemento)

        for servicio in self.sistema.consultar_servicios():
            self.lista_servicios.insert(
                "", tk.END,
                values=(servicio.identificacion, servicio.nombre,
                        servicio.tarifa, type(servicio).__name__,
                        "Si" if servicio.disponible else "No")
            )

    # ---------------- Reservas ----------------

    def crear_pestana_reservas(self):
        marco = ttk.LabelFrame(self.pestana_reservas,
                               text="Registro de reservas", padding=10)
        marco.pack(fill="x", padx=15, pady=10)

        def fila(numero, texto):
            ttk.Label(marco, text=texto).grid(row=numero, column=0,
                                              sticky="w", pady=3)

        fila(0, "Codigo de reserva:")
        self.id_reserva = ttk.Entry(marco, width=43)
        self.id_reserva.grid(row=0, column=1, pady=3, sticky="w")

        fila(1, "Cliente:")
        self.cliente_reserva = ttk.Combobox(marco, state="readonly", width=40)
        self.cliente_reserva.grid(row=1, column=1, pady=3)

        fila(2, "Servicio:")
        self.servicio_reserva = ttk.Combobox(marco, state="readonly", width=40)
        self.servicio_reserva.grid(row=2, column=1, pady=3)
        self.servicio_reserva.bind(
            "<<ComboboxSelected>>", self.actualizar_campos_servicio
        )

        fila(3, "Fecha (DD/MM/AAAA):")
        self.fecha_reserva = ttk.Entry(marco, width=43)
        self.fecha_reserva.grid(row=3, column=1, pady=3)

        fila(4, "Duracion (horas):")
        self.duracion_reserva = ttk.Entry(marco, width=43)
        self.duracion_reserva.grid(row=4, column=1, pady=3)

        fila(5, "Capacidad de sala:")
        self.capacidad_reserva = ttk.Entry(marco, width=43)
        self.capacidad_reserva.grid(row=5, column=1, pady=3)

        fila(6, "Cantidad de equipos:")
        self.cantidad_reserva = ttk.Entry(marco, width=43)
        self.cantidad_reserva.grid(row=6, column=1, pady=3)

        fila(7, "Modalidad de asesoria:")
        self.modalidad_reserva = ttk.Combobox(
            marco, values=["virtual", "presencial"],
            state="readonly", width=40
        )
        self.modalidad_reserva.grid(row=7, column=1, pady=3)

        self.actualizar_campos_servicio()

        # Parametros de calculo (columna derecha)
        ttk.Label(marco, text="Impuesto (0 a 1):").grid(
            row=0, column=2, sticky="w", padx=(25, 5))
        self.impuesto_reserva = ttk.Entry(marco, width=10)
        self.impuesto_reserva.insert(0, "0.19")
        self.impuesto_reserva.grid(row=0, column=3)

        ttk.Label(marco, text="Descuento (0 a 1):").grid(
            row=1, column=2, sticky="w", padx=(25, 5))
        self.descuento_reserva = ttk.Entry(marco, width=10)
        self.descuento_reserva.insert(0, "0")
        self.descuento_reserva.grid(row=1, column=3)

        ttk.Label(marco, text="Recargo (0 a 1):").grid(
            row=2, column=2, sticky="w", padx=(25, 5))
        self.recargo_reserva = ttk.Entry(marco, width=10)
        self.recargo_reserva.insert(0, "0")
        self.recargo_reserva.grid(row=2, column=3)

        ttk.Button(marco, text="Registrar reserva",
                   command=self.registrar_reserva
                   ).grid(row=8, column=1, pady=8, sticky="w")

        botones = ttk.Frame(self.pestana_reservas)
        botones.pack(pady=3)
        ttk.Button(botones, text="Confirmar reserva",
                   command=self.confirmar_reserva).pack(side="left", padx=5)
        ttk.Button(botones, text="Cancelar reserva",
                   command=self.cancelar_reserva).pack(side="left", padx=5)
        ttk.Button(botones, text="Procesar reserva",
                   command=self.procesar_reserva).pack(side="left", padx=5)

        self.lista_reservas = ttk.Treeview(
            self.pestana_reservas,
            columns=("id", "cliente", "servicio", "tipo", "fecha",
                     "duracion", "estado", "costo"),
            show="headings", height=8
        )
        for col, texto, ancho in (("id", "Codigo", 60),
                                  ("cliente", "Cliente", 150),
                                  ("servicio", "Servicio", 150),
                                  ("tipo", "Tipo", 110),
                                  ("fecha", "Fecha", 90),
                                  ("duracion", "Duracion (h)", 80),
                                  ("estado", "Estado", 90),
                                  ("costo", "Costo", 110)):
            self.lista_reservas.heading(col, text=texto)
            self.lista_reservas.column(col, width=ancho)
        self.lista_reservas.pack(fill="both", expand=True, padx=15, pady=8)

        self.actualizar_listas_reservas()
        self.actualizar_reservas()

    def actualizar_campos_servicio(self, evento=None):
        """Activa solo el campo que aplica al tipo de servicio elegido."""
        seleccion = self.servicio_reserva.get()
        servicio = None
        if seleccion:
            try:
                servicio = self.sistema.buscar_servicio(
                    seleccion.split(" - ")[0]
                )
            except ErrorSoftwareFJ:
                servicio = None

        aplica = {
            self.capacidad_reserva: isinstance(servicio, ReservaSala),
            self.cantidad_reserva: isinstance(servicio, AlquilerEquipo),
            self.modalidad_reserva: isinstance(servicio, Asesoria),
        }

        for campo, activo in aplica.items():
            if isinstance(campo, ttk.Combobox):
                campo.configure(state="readonly" if activo else "disabled")
                if not activo:
                    campo.set("")
            else:
                campo.configure(state="normal")
                if not activo:
                    campo.delete(0, tk.END)
                    campo.configure(state="disabled")

    def actualizar_listas_reservas(self):
        self.cliente_reserva["values"] = [
            f"{c.identificacion} - {c.nombre}"
            for c in self.sistema.consultar_clientes()
        ]
        self.servicio_reserva["values"] = [
            f"{s.identificacion} - {s.nombre}"
            for s in self.sistema.consultar_servicios()
        ]

    def registrar_reserva(self):
        try:
            cliente_sel = self.cliente_reserva.get()
            servicio_sel = self.servicio_reserva.get()

            if not cliente_sel or not servicio_sel:
                lanzar_error("Debe seleccionar un cliente y un servicio.")

            cliente = self.sistema.buscar_cliente(cliente_sel.split(" - ")[0])
            servicio = self.sistema.buscar_servicio(servicio_sel.split(" - ")[0])

            duracion = a_decimal(self.duracion_reserva.get(), "La duracion")

            parametros = {}
            if isinstance(servicio, ReservaSala):
                parametros["capacidad"] = a_entero(
                    self.capacidad_reserva.get(), "La capacidad")
            elif isinstance(servicio, AlquilerEquipo):
                parametros["cantidad"] = a_entero(
                    self.cantidad_reserva.get(), "La cantidad")
            elif isinstance(servicio, Asesoria):
                parametros["modalidad"] = self.modalidad_reserva.get() or None

            reserva = Reserva(
                self.id_reserva.get(), cliente, servicio,
                self.fecha_reserva.get(), duracion, **parametros
            )
            self.sistema.registrar_reserva(reserva)

            messagebox.showinfo("Reserva registrada",
                                "La reserva fue creada correctamente.")

            for campo in (self.id_reserva, self.fecha_reserva,
                          self.duracion_reserva):
                campo.delete(0, tk.END)

            # Los campos propios del servicio se limpian reiniciando la seleccion
            self.servicio_reserva.set("")
            self.actualizar_campos_servicio()

            self.actualizar_reservas()

        except Exception as error:
            self.mostrar_error("Error en la reserva", error)

    def obtener_reserva_seleccionada(self):
        seleccion = self.lista_reservas.selection()
        if not seleccion:
            lanzar_error("Seleccione una reserva de la lista.")

        valores = self.lista_reservas.item(seleccion[0], "values")
        return self.sistema.buscar_reserva(str(valores[0]))

    def confirmar_reserva(self):
        try:
            self.obtener_reserva_seleccionada().confirmar()
            messagebox.showinfo("Reserva confirmada", "La reserva fue confirmada.")
            self.actualizar_reservas()
        except Exception as error:
            self.mostrar_error("Error", error)

    def cancelar_reserva(self):
        try:
            self.obtener_reserva_seleccionada().cancelar()
            messagebox.showinfo("Reserva cancelada", "La reserva fue cancelada.")
            self.actualizar_reservas()
        except Exception as error:
            self.mostrar_error("Error", error)

    def procesar_reserva(self):
        try:
            reserva = self.obtener_reserva_seleccionada()

            total = reserva.procesar(
                impuesto=a_decimal(self.impuesto_reserva.get(), "El impuesto"),
                descuento=a_decimal(self.descuento_reserva.get(), "El descuento"),
                recargo=a_decimal(self.recargo_reserva.get(), "El recargo"),
            )

            messagebox.showinfo(
                "Reserva procesada",
                f"El valor total de la reserva es: ${total:,.2f}"
            )
            self.actualizar_reservas()

        except Exception as error:
            self.mostrar_error("Error al procesar", error)

    def actualizar_reservas(self):
        for elemento in self.lista_reservas.get_children():
            self.lista_reservas.delete(elemento)

        for reserva in self.sistema.consultar_reservas():
            costo = "" if reserva.costo is None else f"${reserva.costo:,.2f}"
            self.lista_reservas.insert(
                "", tk.END,
                values=(reserva.identificacion, reserva.cliente.nombre,
                        reserva.servicio.nombre,
                        type(reserva.servicio).__name__, reserva.fecha,
                        reserva.duracion, reserva.estado, costo)
            )

    # ---------------- Consultas ----------------

    def crear_pestana_consultas(self):
        marco = ttk.LabelFrame(self.pestana_consultas,
                               text="Resumen del sistema", padding=20)
        marco.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Button(marco, text="Consultar resumen",
                   command=self.mostrar_resumen).pack(pady=10)

        self.texto_resumen = tk.Text(marco, height=18, width=90,
                                     font=("Arial", 11))
        self.texto_resumen.pack(fill="both", expand=True, pady=10)

    def mostrar_resumen(self):
        resumen = self.sistema.mostrar_resumen()
        detalle = "\n\n".join(
            r.describir() for r in self.sistema.consultar_reservas()
        )

        self.texto_resumen.delete("1.0", tk.END)
        self.texto_resumen.insert(tk.END, resumen)
        if detalle:
            self.texto_resumen.insert(
                tk.END, "\n\n--- DETALLE DE RESERVAS ---\n\n" + detalle
            )
