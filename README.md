# Sistema Integral de Gestión de Clientes y Servicios – Software FJ

Proyecto organizado en módulos para separar las responsabilidades del sistema.

## Estructura

```text
software_fj_reorganizado/
├── main.py
├── README.md
├── README.txt
├── .gitignore
└── software_fj/
    ├── __init__.py
    ├── excepciones.py
    ├── utilidades.py
    ├── calculadora.py
    ├── entidades.py
    ├── servicios.py
    ├── reservas.py
    ├── sistema.py
    ├── demostracion.py
    ├── pruebas.py
    ├── interfaz.py
    └── principal.py
```

## Requisitos

- Python 3.10 o superior.
- La lógica y las pruebas usan la biblioteca estándar de Python.
- La interfaz gráfica utiliza Tkinter, que normalmente viene con Python. En algunos entornos Linux puede requerir instalar el paquete Tk del sistema.

## Ejecutar el programa

Abre una terminal en la carpeta que contiene `main.py` y ejecuta:

```bash
python main.py
```

El programa ejecuta la demostración, las pruebas automatizadas y luego intenta abrir la interfaz gráfica. En GitHub Codespaces la ventana Tkinter puede no abrir porque el entorno normalmente no tiene escritorio gráfico; la demostración y las pruebas sí se pueden ejecutar.

## Ejecutar solamente las pruebas

Desde la carpeta que contiene `main.py`:

```bash
python -m unittest software_fj.pruebas -v
```

## Importante

- Mantén la carpeta `software_fj` junto a `main.py`.
- No ejecutes los módulos internos individualmente; utiliza `main.py` como punto de entrada.
- `sistema.log` se genera automáticamente al ejecutar el programa y está excluido del repositorio mediante `.gitignore`.
