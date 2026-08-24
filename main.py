import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

DB_NAME = "punto_control.db"


# =========================================================
# BASE DE DATOS
# =========================================================

def conectar():
    return sqlite3.connect(DB_NAME)


def crear_base():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departamento TEXT NOT NULL,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            torre TEXT NOT NULL,
            numero TEXT NOT NULL,
            habilitado TEXT NOT NULL
        )
    """)

    # Revisar las columnas que ya existen
    cursor.execute("PRAGMA table_info(departamentos)")
    columnas = [fila[1] for fila in cursor.fetchall()]

    # Agregar columnas que falten
    if "departamento" not in columnas:
        cursor.execute(
            "ALTER TABLE departamentos ADD COLUMN departamento TEXT"
        )

    if "nombre" not in columnas:
        cursor.execute(
            "ALTER TABLE departamentos ADD COLUMN nombre TEXT"
        )

    if "apellido" not in columnas:
        cursor.execute(
            "ALTER TABLE departamentos ADD COLUMN apellido TEXT"
        )

    if "torre" not in columnas:
        cursor.execute(
            "ALTER TABLE departamentos ADD COLUMN torre TEXT"
        )

    if "numero" not in columnas:
        cursor.execute(
            "ALTER TABLE departamentos ADD COLUMN numero TEXT"
        )

    if "habilitado" not in columnas:
        cursor.execute(
            "ALTER TABLE departamentos ADD COLUMN habilitado TEXT"
        )

    conexion.commit()
    conexion.close()
# =========================================================
# GUARDAR
# =========================================================

def guardar():
    departamento = entrada_departamento.get().strip()
    nombre = entrada_nombre.get().strip()
    apellido = entrada_apellido.get().strip()
    torre = entrada_torre.get().strip()
    numero = entrada_numero.get().strip()
    habilitado = combo_estado.get()

    if not departamento or not nombre or not apellido:
        messagebox.showwarning(
            "Datos incompletos",
            "Completa departamento, nombre y apellido."
        )
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO departamentos
        (departamento, nombre, apellido, torre, numero, habilitado)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        departamento,
        nombre,
        apellido,
        torre,
        numero,
        habilitado
    ))

    conexion.commit()
    conexion.close()

    messagebox.showinfo(
        "Guardado",
        "El departamento fue guardado correctamente."
    )

    limpiar()
    cargar_datos()


# =========================================================
# AGREGAR
# =========================================================

def agregar():
    guardar()


# =========================================================
# BUSCAR
# =========================================================

def buscar():
    texto = entrada_buscar.get().strip()

    conexion = conectar()
    cursor = conexion.cursor()

    buscar_texto = "%" + texto + "%"

    cursor.execute("""
        SELECT
            id,
            departamento,
            nombre,
            apellido,
            torre,
            numero,
            habilitado
        FROM departamentos
        WHERE departamento LIKE ?
           OR nombre LIKE ?
           OR apellido LIKE ?
           OR torre LIKE ?
           OR numero LIKE ?
           OR habilitado LIKE ?
        ORDER BY id DESC
    """, (
        buscar_texto,
        buscar_texto,
        buscar_texto,
        buscar_texto,
        buscar_texto,
        buscar_texto
    ))

    resultados = cursor.fetchall()

    conexion.close()

    mostrar_datos(resultados)
    texto = entrada_buscar.get().strip()

    conexion = conectar()
    cursor = conexion.cursor()

    if texto == "":
        cursor.execute("""
            SELECT * FROM departamentos
            ORDER BY id DESC
        """)
    else:
        buscar_texto = "%" + texto + "%"

        cursor.execute("""
            SELECT * FROM departamentos
            WHERE departamento LIKE ?
               OR nombre LIKE ?
               OR apellido LIKE ?
               OR torre LIKE ?
               OR numero LIKE ?
               OR habilitado LIKE ?
            ORDER BY id DESC
        """, (
            buscar_texto,
            buscar_texto,
            buscar_texto,
            buscar_texto,
            buscar_texto,
            buscar_texto
        ))

    resultados = cursor.fetchall()

    conexion.close()

    mostrar_datos(resultados)


# =========================================================
# CARGAR TODOS
# =========================================================

def cargar_datos():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id,
            departamento,
            nombre,
            apellido,
            torre,
            numero,
            habilitado
        FROM departamentos
        ORDER BY id DESC
    """)

    resultados = cursor.fetchall()

    conexion.close()

    mostrar_datos(resultados)
# =========================================================
# MOSTRAR DATOS
# =========================================================

def mostrar_datos(datos):
    for elemento in tabla.get_children():
        tabla.delete(elemento)

    for registro in datos:
        tabla.insert(
            "",
            tk.END,
            values=(
                registro[0],
                registro[1],
                registro[2],
                registro[3],
                registro[4],
                registro[5],
                registro[6]
            )
        )


# =========================================================
# ELIMINAR
# =========================================================

def eliminar():
    seleccionado = tabla.selection()

    if not seleccionado:
        messagebox.showwarning(
            "Eliminar",
            "Selecciona un departamento de la tabla."
        )
        return

    item = tabla.item(seleccionado[0])
    valores = item["values"]

    id_departamento = valores[0]

    confirmar = messagebox.askyesno(
        "Confirmar eliminación",
        "¿Seguro que quieres eliminar este departamento?"
    )

    if not confirmar:
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM departamentos WHERE id = ?",
        (id_departamento,)
    )

    conexion.commit()
    conexion.close()

    messagebox.showinfo(
        "Eliminado",
        "El departamento fue eliminado."
    )

    cargar_datos()


# =========================================================
# LIMPIAR
# =========================================================

def limpiar():
    entrada_departamento.delete(0, tk.END)
    entrada_nombre.delete(0, tk.END)
    entrada_apellido.delete(0, tk.END)
    entrada_torre.delete(0, tk.END)
    entrada_numero.delete(0, tk.END)

    combo_estado.set("Habilitado")


# =========================================================
# VENTANA PRINCIPAL
# =========================================================

crear_base()

ventana = tk.Tk()

ventana.title("Punto de Control")
ventana.geometry("1050x700")
ventana.minsize(900, 600)


# =========================================================
# ESTILO
# =========================================================

estilo = ttk.Style()

try:
    estilo.theme_use("clam")
except:
    pass

estilo.configure(
    "Treeview",
    rowheight=32,
    font=("Arial", 10)
)

estilo.configure(
    "Treeview.Heading",
    font=("Arial", 10, "bold")
)

estilo.configure(
    "TButton",
    font=("Arial", 10, "bold"),
    padding=8
)


# =========================================================
# ENCABEZADO
# =========================================================

encabezado = tk.Frame(
    ventana,
    bg="#17202A",
    height=80
)

encabezado.pack(
    fill="x"
)

titulo = tk.Label(
    encabezado,
    text="PUNTO DE CONTROL",
    bg="#17202A",
    fg="white",
    font=("Arial", 24, "bold")
)

titulo.pack(
    pady=(15, 0)
)

subtitulo = tk.Label(
    encabezado,
    text="Administración de departamentos",
    bg="#17202A",
    fg="#D5D8DC",
    font=("Arial", 10)
)

subtitulo.pack()


# =========================================================
# FORMULARIO
# =========================================================

formulario = tk.LabelFrame(
    ventana,
    text="  Datos del departamento  ",
    font=("Arial", 11, "bold"),
    padx=15,
    pady=15
)

formulario.pack(
    fill="x",
    padx=20,
    pady=15
)


# Departamento

tk.Label(
    formulario,
    text="Departamento:"
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=8,
    pady=6
)

entrada_departamento = ttk.Entry(
    formulario,
    width=25
)

entrada_departamento.grid(
    row=0,
    column=1,
    padx=8
)


# Nombre

tk.Label(
    formulario,
    text="Nombre:"
).grid(
    row=0,
    column=2,
    sticky="w",
    padx=8
)

entrada_nombre = ttk.Entry(
    formulario,
    width=25
)

entrada_nombre.grid(
    row=0,
    column=3,
    padx=8
)


# Apellido

tk.Label(
    formulario,
    text="Apellido:"
).grid(
    row=1,
    column=0,
    sticky="w",
    padx=8,
    pady=6
)

entrada_apellido = ttk.Entry(
    formulario,
    width=25
)

entrada_apellido.grid(
    row=1,
    column=1,
    padx=8
)


# Torre

tk.Label(
    formulario,
    text="Torre:"
).grid(
    row=1,
    column=2,
    sticky="w",
    padx=8
)

entrada_torre = ttk.Entry(
    formulario,
    width=25
)

entrada_torre.grid(
    row=1,
    column=3,
    padx=8
)


# Número

tk.Label(
    formulario,
    text="Número:"
).grid(
    row=2,
    column=0,
    sticky="w",
    padx=8,
    pady=6
)

entrada_numero = ttk.Entry(
    formulario,
    width=25
)

entrada_numero.grid(
    row=2,
    column=1,
    padx=8
)


# Estado

tk.Label(
    formulario,
    text="Estado:"
).grid(
    row=2,
    column=2,
    sticky="w",
    padx=8
)

combo_estado = ttk.Combobox(
    formulario,
    values=[
        "Habilitado",
        "No habilitado"
    ],
    state="readonly",
    width=22
)

combo_estado.set("Habilitado")

combo_estado.grid(
    row=2,
    column=3,
    padx=8
)


# =========================================================
# BOTONES
# =========================================================

zona_botones = tk.Frame(
    ventana
)

zona_botones.pack(
    fill="x",
    padx=20,
    pady=5
)


boton_agregar = ttk.Button(
    zona_botones,
    text="➕ AGREGAR",
    command=agregar
)

boton_agregar.pack(
    side="left",
    padx=5
)


boton_guardar = ttk.Button(
    zona_botones,
    text="💾 GUARDAR",
    command=guardar
)

boton_guardar.pack(
    side="left",
    padx=5
)


boton_eliminar = ttk.Button(
    zona_botones,
    text="🗑 ELIMINAR",
    command=eliminar
)

boton_eliminar.pack(
    side="left",
    padx=5
)


boton_limpiar = ttk.Button(
    zona_botones,
    text="🧹 LIMPIAR",
    command=limpiar
)

boton_limpiar.pack(
    side="left",
    padx=5
)


boton_actualizar = ttk.Button(
    zona_botones,
    text="🔄 ACTUALIZAR",
    command=cargar_datos
)

boton_actualizar.pack(
    side="left",
    padx=5
)


# =========================================================
# BUSCADOR
# =========================================================

busqueda = tk.LabelFrame(
    ventana,
    text="  Buscar  ",
    font=("Arial", 11, "bold"),
    padx=10,
    pady=10
)

busqueda.pack(
    fill="x",
    padx=20,
    pady=10
)


entrada_buscar = ttk.Entry(
    busqueda,
    width=60
)

entrada_buscar.pack(
    side="left",
    padx=5
)


boton_buscar = ttk.Button(
    busqueda,
    text="🔎 BUSCAR",
    command=buscar
)

boton_buscar.pack(
    side="left",
    padx=5
)




# =========================================================
# TABLA
# =========================================================

marco_tabla = tk.Frame(
    ventana
)

marco_tabla.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)


columnas = (
    "ID",
    "Departamento",
    "Nombre",
    "Apellido",
    "Torre",
    "Número",
    "Estado"
)


tabla = ttk.Treeview(
    marco_tabla,
    columns=columnas,
    show="headings"
)


for columna in columnas:

    tabla.heading(
        columna,
        text=columna
    )

    tabla.column(
        columna,
        anchor="center",
        width=120
    )


tabla.column(
    "ID",
    width=50
)


tabla.pack(
    side="left",
    fill="both",
    expand=True
)


barra = ttk.Scrollbar(
    marco_tabla,
    orient="vertical",
    command=tabla.yview
)

barra.pack(
    side="right",
    fill="y"
)

tabla.configure(
    yscrollcommand=barra.set
)


# =========================================================
# INICIAR
# =========================================================

cargar_datos()

ventana.mainloop()

