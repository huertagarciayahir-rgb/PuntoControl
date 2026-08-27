import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
from datetime import datetime

from database import crear_base, conectar, registrar_historial


# =========================================================
# INICIALIZACIÓN
# =========================================================

crear_base()


def preparar_base():
    """
    Crea únicamente las tablas nuevas que necesita el sistema.
    No borra ni modifica las tablas existentes.
    """
    conexion = conectar()
    cursor = conexion.cursor()

    # -----------------------------------------------------
    # VEHÍCULOS
    # -----------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departamento_id INTEGER NOT NULL,
            persona_id INTEGER,
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            color TEXT,
            placas TEXT NOT NULL,
            observaciones TEXT,
            estado TEXT NOT NULL DEFAULT 'Habilitado',
            FOREIGN KEY (departamento_id)
                REFERENCES departamentos(id)
                ON DELETE RESTRICT,
            FOREIGN KEY (persona_id)
                REFERENCES personas(id)
                ON DELETE SET NULL
        )
    """)

    # -----------------------------------------------------
    # AUTORIZADOS
    # -----------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS autorizados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departamento_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            telefono TEXT,
            tipo_autorizacion TEXT NOT NULL,
            vigencia TEXT,
            observaciones TEXT,
            estado TEXT NOT NULL DEFAULT 'Activo',
            FOREIGN KEY (departamento_id)
                REFERENCES departamentos(id)
                ON DELETE RESTRICT
        )
    """)

    # -----------------------------------------------------
    # RESTRINGIDOS
    # -----------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS restringidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departamento_id INTEGER,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            tipo_restriccion TEXT NOT NULL,
            fecha_inicio TEXT,
            fecha_fin TEXT,
            observaciones TEXT,
            activo TEXT NOT NULL DEFAULT 'Sí',
            FOREIGN KEY (departamento_id)
                REFERENCES departamentos(id)
                ON DELETE SET NULL
        )
    """)

    # -----------------------------------------------------
    # USUARIOS
    # -----------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            nombre TEXT NOT NULL,
            rol TEXT NOT NULL,
            activo TEXT NOT NULL DEFAULT 'Sí'
        )
    """)

    conexion.commit()

    # -----------------------------------------------------
    # USUARIO ADMINISTRADOR INICIAL
    # -----------------------------------------------------
    cursor.execute("""
        SELECT id
        FROM usuarios
        WHERE usuario = ?
    """, ("admin",))

    if cursor.fetchone() is None:
        password = hashlib.sha256(
            "1234".encode("utf-8")
        ).hexdigest()

        cursor.execute("""
            INSERT INTO usuarios
            (usuario, password, nombre, rol, activo)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "admin",
            password,
            "Administrador",
            "Administrador",
            "Sí"
        ))

    conexion.commit()
    conexion.close()


preparar_base()


# =========================================================
# VARIABLES DEL SISTEMA
# =========================================================

usuario_actual = None
rol_actual = None
tema_oscuro = False


# =========================================================
# FUNCIONES GENERALES
# =========================================================

def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


def obtener_departamentos():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, departamento, torre, numero
        FROM departamentos
        ORDER BY departamento
    """)

    datos = cursor.fetchall()
    conexion.close()

    return datos


def registrar_accion(accion, departamento="", nombre="",
                     apellido="", torre="", numero=""):

    try:
        registrar_historial(
            accion,
            departamento,
            nombre,
            apellido,
            torre,
            numero
        )
    except Exception:
        pass


def limpiar_treeview(tabla):
    for item in tabla.get_children():
        tabla.delete(item)


def aplicar_permisos(widget=None):
    """
    Administrador:
        Todo permitido.

    Supervisor:
        Puede consultar, agregar y editar.

    Guardia:
        Consulta.
    """

    if widget is None:
        return

    if rol_actual == "Administrador":
        return

    if rol_actual == "Supervisor":
        return

    if rol_actual == "Guardia":
        try:
            widget.configure(state="disabled")
        except tk.TclError:
            pass


# =========================================================
# LOGIN
# =========================================================

def mostrar_login():

    global usuario_actual
    global rol_actual

    ventana_login = tk.Toplevel(ventana)
    ventana_login.title("Inicio de sesión")
    ventana_login.geometry("430x350")
    ventana_login.resizable(False, False)
    ventana_login.transient(ventana)
    ventana_login.grab_set()

    marco = ttk.Frame(
        ventana_login,
        padding=25
    )
    marco.pack(fill="both", expand=True)

    ttk.Label(
        marco,
        text="🔐 PUNTO DE CONTROL",
        font=("Arial", 20, "bold")
    ).pack(pady=(10, 25))

    ttk.Label(
        marco,
        text="Usuario"
    ).pack()

    entrada_usuario = ttk.Entry(
        marco,
        width=32
    )
    entrada_usuario.pack(pady=5)

    ttk.Label(
        marco,
        text="Contraseña"
    ).pack(pady=(10, 0))

    entrada_password = ttk.Entry(
        marco,
        width=32,
        show="*"
    )
    entrada_password.pack(pady=5)

    def iniciar():

        usuario = entrada_usuario.get().strip()
        password = entrada_password.get()

        if not usuario or not password:
            messagebox.showwarning(
                "Login",
                "Completa usuario y contraseña.",
                parent=ventana_login
            )
            return

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, usuario, nombre, rol, activo
            FROM usuarios
            WHERE usuario = ?
              AND password = ?
        """, (
            usuario,
            hash_password(password)
        ))

        resultado = cursor.fetchone()
        conexion.close()

        if resultado is None:
            messagebox.showerror(
                "Login",
                "Usuario o contraseña incorrectos.",
                parent=ventana_login
            )
            return

        if resultado[4] != "Sí":
            messagebox.showerror(
                "Login",
                "El usuario está desactivado.",
                parent=ventana_login
            )
            return

        usuario_actual = resultado[1]
        rol_actual = resultado[3]

        etiqueta_usuario.config(
            text=f"Usuario: {usuario_actual} | Rol: {rol_actual}"
        )

        registrar_accion(
            "Inicio de sesión",
            nombre=usuario_actual
        )

        ventana_login.destroy()

        messagebox.showinfo(
            "Bienvenido",
            f"Sesión iniciada correctamente.\n\n"
            f"Usuario: {usuario_actual}\n"
            f"Rol: {rol_actual}"
        )

    ttk.Button(
        marco,
        text="INICIAR SESIÓN",
        command=iniciar
    ).pack(pady=25)

    entrada_usuario.focus_set()


# =========================================================
# CERRAR SESIÓN
# =========================================================

def cerrar_sesion():

    global usuario_actual
    global rol_actual

    if usuario_actual is None:
        messagebox.showinfo(
            "Sesión",
            "No hay una sesión iniciada."
        )
        return

    registrar_accion(
        "Cierre de sesión",
        nombre=usuario_actual
    )

    usuario_actual = None
    rol_actual = None

    etiqueta_usuario.config(
        text="Usuario: No iniciado"
    )

    messagebox.showinfo(
        "Sesión",
        "Sesión cerrada."
    )


# =========================================================
# USUARIOS
# =========================================================

def ventana_usuarios():

    if rol_actual != "Administrador":
        messagebox.showwarning(
            "Permisos",
            "Solo un Administrador puede administrar usuarios."
        )
        return

    win = tk.Toplevel(ventana)
    win.title("Usuarios y permisos")
    win.geometry("850x600")

    formulario = ttk.LabelFrame(
        win,
        text="Datos del usuario",
        padding=15
    )
    formulario.pack(
        fill="x",
        padx=15,
        pady=15
    )

    ttk.Label(
        formulario,
        text="Usuario:"
    ).grid(row=0, column=0, padx=5, pady=5)

    entrada_usuario = ttk.Entry(
        formulario,
        width=25
    )
    entrada_usuario.grid(row=0, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Nombre:"
    ).grid(row=0, column=2, padx=5)

    entrada_nombre = ttk.Entry(
        formulario,
        width=25
    )
    entrada_nombre.grid(row=0, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Contraseña:"
    ).grid(row=1, column=0, padx=5, pady=5)

    entrada_password = ttk.Entry(
        formulario,
        width=25,
        show="*"
    )
    entrada_password.grid(row=1, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Rol:"
    ).grid(row=1, column=2, padx=5)

    combo_rol = ttk.Combobox(
        formulario,
        values=[
            "Administrador",
            "Supervisor",
            "Guardia"
        ],
        state="readonly",
        width=22
    )
    combo_rol.set("Guardia")
    combo_rol.grid(row=1, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Estado:"
    ).grid(row=2, column=0, padx=5, pady=5)

    combo_estado = ttk.Combobox(
        formulario,
        values=["Sí", "No"],
        state="readonly",
        width=22
    )
    combo_estado.set("Sí")
    combo_estado.grid(row=2, column=1, padx=5)

    tabla = ttk.Treeview(
        win,
        columns=(
            "ID",
            "Usuario",
            "Nombre",
            "Rol",
            "Activo"
        ),
        show="headings"
    )

    for columna in (
        "ID",
        "Usuario",
        "Nombre",
        "Rol",
        "Activo"
    ):
        tabla.heading(columna, text=columna)
        tabla.column(
            columna,
            anchor="center",
            width=150
        )

    tabla.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    id_editando = [None]

    def cargar():

        limpiar_treeview(tabla)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, usuario, nombre, rol, activo
            FROM usuarios
            ORDER BY id DESC
        """)

        registros = cursor.fetchall()
        conexion.close()

        for registro in registros:
            tabla.insert(
                "",
                tk.END,
                values=registro
            )

    def limpiar():

        entrada_usuario.delete(0, tk.END)
        entrada_nombre.delete(0, tk.END)
        entrada_password.delete(0, tk.END)
        combo_rol.set("Guardia")
        combo_estado.set("Sí")
        id_editando[0] = None

    def editar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Usuarios",
                "Selecciona un usuario."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        id_editando[0] = datos[0]

        entrada_usuario.delete(0, tk.END)
        entrada_usuario.insert(0, datos[1])

        entrada_nombre.delete(0, tk.END)
        entrada_nombre.insert(0, datos[2])

        combo_rol.set(datos[3])
        combo_estado.set(datos[4])

        entrada_password.delete(0, tk.END)

    def guardar():

        usuario = entrada_usuario.get().strip()
        nombre = entrada_nombre.get().strip()
        password = entrada_password.get()
        rol = combo_rol.get()
        activo = combo_estado.get()

        if not usuario or not nombre:
            messagebox.showwarning(
                "Usuarios",
                "Completa usuario y nombre."
            )
            return

        conexion = conectar()
        cursor = conexion.cursor()

        try:

            if id_editando[0] is None:

                if not password:
                    messagebox.showwarning(
                        "Usuarios",
                        "La contraseña es obligatoria al crear."
                    )
                    conexion.close()
                    return

                cursor.execute("""
                    INSERT INTO usuarios
                    (usuario, password, nombre, rol, activo)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    usuario,
                    hash_password(password),
                    nombre,
                    rol,
                    activo
                ))

                accion = "Alta de usuario"

            else:

                if password:
                    cursor.execute("""
                        UPDATE usuarios
                        SET usuario = ?,
                            password = ?,
                            nombre = ?,
                            rol = ?,
                            activo = ?
                        WHERE id = ?
                    """, (
                        usuario,
                        hash_password(password),
                        nombre,
                        rol,
                        activo,
                        id_editando[0]
                    ))
                else:
                    cursor.execute("""
                        UPDATE usuarios
                        SET usuario = ?,
                            nombre = ?,
                            rol = ?,
                            activo = ?
                        WHERE id = ?
                    """, (
                        usuario,
                        nombre,
                        rol,
                        activo,
                        id_editando[0]
                    ))

                accion = "Edición de usuario"

            conexion.commit()

        except sqlite3.IntegrityError:
            conexion.rollback()

            messagebox.showerror(
                "Usuarios",
                "Ese nombre de usuario ya existe."
            )

            conexion.close()
            return

        conexion.close()

        registrar_accion(
            accion,
            nombre=nombre
        )

        limpiar()
        cargar()

        messagebox.showinfo(
            "Usuarios",
            "Usuario guardado correctamente."
        )

    def eliminar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Usuarios",
                "Selecciona un usuario."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        if datos[1] == "admin":
            messagebox.showwarning(
                "Usuarios",
                "El usuario admin no puede eliminarse."
            )
            return

        if not messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar al usuario {datos[1]}?"
        ):
            return

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute(
            "DELETE FROM usuarios WHERE id = ?",
            (datos[0],)
        )

        conexion.commit()
        conexion.close()

        registrar_accion(
            "Eliminación de usuario",
            nombre=datos[2]
        )

        cargar()

    botones = ttk.Frame(win)
    botones.pack(fill="x", padx=15, pady=10)

    ttk.Button(
        botones,
        text="GUARDAR",
        command=guardar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="EDITAR",
        command=editar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="ELIMINAR",
        command=eliminar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="LIMPIAR",
        command=limpiar
    ).pack(side="left", padx=5)

    cargar()


# =========================================================
# PERSONAS / RESIDENTES
# =========================================================

def abrir_personas():

    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Personas",
            "Selecciona primero un departamento."
        )
        return

    datos_departamento = tabla.item(
        seleccion[0]
    )["values"]

    departamento_id = datos_departamento[0]

    win = tk.Toplevel(ventana)
    win.title("Personas / Residentes")
    win.geometry("950x700")

    ttk.Label(
        win,
        text=f"Personas del departamento {datos_departamento[1]}",
        font=("Arial", 18, "bold")
    ).pack(pady=15)

    formulario = ttk.LabelFrame(
        win,
        text="Datos de la persona",
        padding=15
    )
    formulario.pack(
        fill="x",
        padx=15
    )

    ttk.Label(
        formulario,
        text="Nombre:"
    ).grid(row=0, column=0, padx=5, pady=5)

    entrada_nombre = ttk.Entry(
        formulario,
        width=25
    )
    entrada_nombre.grid(row=0, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Apellido:"
    ).grid(row=0, column=2, padx=5)

    entrada_apellido = ttk.Entry(
        formulario,
        width=25
    )
    entrada_apellido.grid(row=0, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Tipo:"
    ).grid(row=1, column=0, padx=5, pady=5)

    combo_tipo = ttk.Combobox(
        formulario,
        values=[
            "Propietario",
            "Residente",
            "Habitante"
        ],
        state="readonly",
        width=22
    )
    combo_tipo.set("Residente")
    combo_tipo.grid(row=1, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Teléfono:"
    ).grid(row=1, column=2, padx=5)

    entrada_telefono = ttk.Entry(
        formulario,
        width=25
    )
    entrada_telefono.grid(row=1, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Estado:"
    ).grid(row=2, column=0, padx=5, pady=5)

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
    combo_estado.grid(row=2, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Observaciones:"
    ).grid(row=2, column=2, padx=5)

    entrada_observaciones = ttk.Entry(
        formulario,
        width=25
    )
    entrada_observaciones.grid(row=2, column=3, padx=5)

    tabla_personas = ttk.Treeview(
        win,
        columns=(
            "ID",
            "Nombre",
            "Apellido",
            "Tipo",
            "Teléfono",
            "Estado"
        ),
        show="headings"
    )

    for columna in (
        "ID",
        "Nombre",
        "Apellido",
        "Tipo",
        "Teléfono",
        "Estado"
    ):
        tabla_personas.heading(
            columna,
            text=columna
        )
        tabla_personas.column(
            columna,
            anchor="center",
            width=130
        )

    tabla_personas.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    id_editando = [None]

    def cargar():

        limpiar_treeview(tabla_personas)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, nombre, apellido, tipo, telefono, estado
            FROM personas
            WHERE departamento_id = ?
            ORDER BY id DESC
        """, (departamento_id,))

        registros = cursor.fetchall()
        conexion.close()

        for registro in registros:
            tabla_personas.insert(
                "",
                tk.END,
                values=registro
            )

    def limpiar():

        entrada_nombre.delete(0, tk.END)
        entrada_apellido.delete(0, tk.END)
        entrada_telefono.delete(0, tk.END)
        entrada_observaciones.delete(0, tk.END)

        combo_tipo.set("Residente")
        combo_estado.set("Habilitado")

        id_editando[0] = None

    def editar():

        seleccion = tabla_personas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Personas",
                "Selecciona una persona."
            )
            return

        datos = tabla_personas.item(
            seleccion[0]
        )["values"]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT nombre, apellido, tipo,
                   telefono, estado, observaciones
            FROM personas
            WHERE id = ?
        """, (datos[0],))

        persona = cursor.fetchone()
        conexion.close()

        if persona is None:
            return

        id_editando[0] = datos[0]

        entrada_nombre.delete(0, tk.END)
        entrada_nombre.insert(0, persona[0])

        entrada_apellido.delete(0, tk.END)
        entrada_apellido.insert(0, persona[1])

        combo_tipo.set(persona[2])

        entrada_telefono.delete(0, tk.END)
        entrada_telefono.insert(0, persona[3] or "")

        combo_estado.set(persona[4])

        entrada_observaciones.delete(0, tk.END)
        entrada_observaciones.insert(
            0,
            persona[5] or ""
        )

    def guardar():

        nombre = entrada_nombre.get().strip()
        apellido = entrada_apellido.get().strip()
        tipo = combo_tipo.get()
        telefono = entrada_telefono.get().strip()
        estado = combo_estado.get()
        observaciones = entrada_observaciones.get().strip()

        if not nombre or not apellido:
            messagebox.showwarning(
                "Personas",
                "Nombre y apellido son obligatorios."
            )
            return

        conexion = conectar()
        cursor = conexion.cursor()

        if id_editando[0] is None:

            cursor.execute("""
                INSERT INTO personas
                (
                    departamento_id,
                    nombre,
                    apellido,
                    tipo,
                    telefono,
                    estado,
                    observaciones
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                departamento_id,
                nombre,
                apellido,
                tipo,
                telefono,
                estado,
                observaciones
            ))

            accion = "Alta de persona"

        else:

            cursor.execute("""
                UPDATE personas
                SET nombre = ?,
                    apellido = ?,
                    tipo = ?,
                    telefono = ?,
                    estado = ?,
                    observaciones = ?
                WHERE id = ?
            """, (
                nombre,
                apellido,
                tipo,
                telefono,
                estado,
                observaciones,
                id_editando[0]
            ))

            accion = "Edición de persona"

        conexion.commit()
        conexion.close()

        registrar_accion(
            accion,
            datos_departamento[1],
            nombre,
            apellido,
            datos_departamento[4],
            datos_departamento[5]
        )

        limpiar()
        cargar()

    def eliminar():

        seleccion = tabla_personas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Personas",
                "Selecciona una persona."
            )
            return

        datos = tabla_personas.item(
            seleccion[0]
        )["values"]

        if not messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar a {datos[1]} {datos[2]}?"
        ):
            return

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute(
            "DELETE FROM personas WHERE id = ?",
            (datos[0],)
        )

        conexion.commit()
        conexion.close()

        registrar_accion(
            "Eliminación de persona",
            datos_departamento[1],
            datos[1],
            datos[2],
            datos_departamento[4],
            datos_departamento[5]
        )

        limpiar()
        cargar()

    botones = ttk.Frame(win)
    botones.pack(fill="x", padx=15, pady=10)

    ttk.Button(
        botones,
        text="GUARDAR",
        command=guardar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="EDITAR",
        command=editar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="ELIMINAR",
        command=eliminar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="LIMPIAR",
        command=limpiar
    ).pack(side="left", padx=5)

    cargar()


# =========================================================
# VEHÍCULOS
# =========================================================

def abrir_vehiculos():

    win = tk.Toplevel(ventana)
    win.title("Vehículos")
    win.geometry("1100x700")

    ttk.Label(
        win,
        text="🚗 VEHÍCULOS",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    formulario = ttk.LabelFrame(
        win,
        text="Datos del vehículo",
        padding=15
    )
    formulario.pack(
        fill="x",
        padx=15
    )

    departamentos = obtener_departamentos()

    mapa_departamentos = {}

    for dato in departamentos:
        texto = f"{dato[1]} | Torre {dato[2]} | {dato[3]}"
        mapa_departamentos[texto] = dato[0]

    ttk.Label(
        formulario,
        text="Departamento:"
    ).grid(row=0, column=0, padx=5, pady=5)

    combo_departamento = ttk.Combobox(
        formulario,
        values=list(mapa_departamentos.keys()),
        state="readonly",
        width=32
    )
    combo_departamento.grid(row=0, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Marca:"
    ).grid(row=0, column=2, padx=5)

    entrada_marca = ttk.Entry(
        formulario,
        width=25
    )
    entrada_marca.grid(row=0, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Modelo:"
    ).grid(row=1, column=0, padx=5, pady=5)

    entrada_modelo = ttk.Entry(
        formulario,
        width=25
    )
    entrada_modelo.grid(row=1, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Color:"
    ).grid(row=1, column=2, padx=5)

    entrada_color = ttk.Entry(
        formulario,
        width=25
    )
    entrada_color.grid(row=1, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Placas:"
    ).grid(row=2, column=0, padx=5, pady=5)

    entrada_placas = ttk.Entry(
        formulario,
        width=25
    )
    entrada_placas.grid(row=2, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Estado:"
    ).grid(row=2, column=2, padx=5)

    combo_estado = ttk.Combobox(
        formulario,
        values=["Habilitado", "No habilitado"],
        state="readonly",
        width=22
    )
    combo_estado.set("Habilitado")
    combo_estado.grid(row=2, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Observaciones:"
    ).grid(row=3, column=0, padx=5, pady=5)

    entrada_observaciones = ttk.Entry(
        formulario,
        width=32
    )
    entrada_observaciones.grid(row=3, column=1, padx=5)

    tabla = ttk.Treeview(
        win,
        columns=(
            "ID",
            "Departamento",
            "Marca",
            "Modelo",
            "Color",
            "Placas",
            "Estado"
        ),
        show="headings"
    )

    for columna in (
        "ID",
        "Departamento",
        "Marca",
        "Modelo",
        "Color",
        "Placas",
        "Estado"
    ):
        tabla.heading(
            columna,
            text=columna
        )
        tabla.column(
            columna,
            anchor="center",
            width=140
        )

    tabla.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    id_editando = [None]

    def cargar():

        limpiar_treeview(tabla)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                v.id,
                d.departamento,
                v.marca,
                v.modelo,
                v.color,
                v.placas,
                v.estado
            FROM vehiculos v
            INNER JOIN departamentos d
                ON d.id = v.departamento_id
            ORDER BY v.id DESC
        """)

        registros = cursor.fetchall()
        conexion.close()

        for registro in registros:
            tabla.insert(
                "",
                tk.END,
                values=registro
            )

    def limpiar():

        combo_departamento.set("")
        entrada_marca.delete(0, tk.END)
        entrada_modelo.delete(0, tk.END)
        entrada_color.delete(0, tk.END)
        entrada_placas.delete(0, tk.END)
        entrada_observaciones.delete(0, tk.END)
        combo_estado.set("Habilitado")

        id_editando[0] = None

    def editar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Vehículos",
                "Selecciona un vehículo."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                departamento_id,
                marca,
                modelo,
                color,
                placas,
                observaciones,
                estado
            FROM vehiculos
            WHERE id = ?
        """, (datos[0],))

        vehiculo = cursor.fetchone()
        conexion.close()

        if not vehiculo:
            return

        id_editando[0] = datos[0]

        for texto, valor in zip(
            mapa_departamentos.keys(),
            mapa_departamentos.values()
        ):
            if valor == vehiculo[0]:
                combo_departamento.set(texto)
                break

        entrada_marca.delete(0, tk.END)
        entrada_marca.insert(0, vehiculo[1])

        entrada_modelo.delete(0, tk.END)
        entrada_modelo.insert(0, vehiculo[2])

        entrada_color.delete(0, tk.END)
        entrada_color.insert(0, vehiculo[3] or "")

        entrada_placas.delete(0, tk.END)
        entrada_placas.insert(0, vehiculo[4])

        entrada_observaciones.delete(0, tk.END)
        entrada_observaciones.insert(
            0,
            vehiculo[5] or ""
        )

        combo_estado.set(vehiculo[6])

    def guardar():

        departamento_texto = combo_departamento.get()
        marca = entrada_marca.get().strip()
        modelo = entrada_modelo.get().strip()
        color = entrada_color.get().strip()
        placas = entrada_placas.get().strip().upper()
        observaciones = entrada_observaciones.get().strip()
        estado = combo_estado.get()

        if not departamento_texto:
            messagebox.showwarning(
                "Vehículos",
                "Selecciona un departamento."
            )
            return

        if not marca or not modelo or not placas:
            messagebox.showwarning(
                "Vehículos",
                "Marca, modelo y placas son obligatorios."
            )
            return

        departamento_id = mapa_departamentos[
            departamento_texto
        ]

        conexion = conectar()
        cursor = conexion.cursor()

        if id_editando[0] is None:

            cursor.execute("""
                INSERT INTO vehiculos
                (
                    departamento_id,
                    marca,
                    modelo,
                    color,
                    placas,
                    observaciones,
                    estado
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                departamento_id,
                marca,
                modelo,
                color,
                placas,
                observaciones,
                estado
            ))

            accion = "Alta de vehículo"

        else:

            cursor.execute("""
                UPDATE vehiculos
                SET departamento_id = ?,
                    marca = ?,
                    modelo = ?,
                    color = ?,
                    placas = ?,
                    observaciones = ?,
                    estado = ?
                WHERE id = ?
            """, (
                departamento_id,
                marca,
                modelo,
                color,
                placas,
                observaciones,
                estado,
                id_editando[0]
            ))

            accion = "Edición de vehículo"

        conexion.commit()
        conexion.close()

        registrar_accion(
            accion,
            departamento=departamento_texto,
            nombre=marca,
            apellido=modelo
        )

        limpiar()
        cargar()

    def eliminar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Vehículos",
                "Selecciona un vehículo."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        if not messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar el vehículo {datos[5]}?"
        ):
            return

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute(
            "DELETE FROM vehiculos WHERE id = ?",
            (datos[0],)
        )

        conexion.commit()
        conexion.close()

        registrar_accion(
            "Eliminación de vehículo",
            departamento=datos[1],
            nombre=datos[2],
            apellido=datos[3]
        )

        cargar()

    botones = ttk.Frame(win)
    botones.pack(fill="x", padx=15, pady=10)

    ttk.Button(
        botones,
        text="GUARDAR",
        command=guardar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="EDITAR",
        command=editar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="ELIMINAR",
        command=eliminar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="LIMPIAR",
        command=limpiar
    ).pack(side="left", padx=5)

    cargar()


# =========================================================
# AUTORIZADOS
# =========================================================

def abrir_autorizados():

    win = tk.Toplevel(ventana)
    win.title("Personas autorizadas")
    win.geometry("1100x720")

    ttk.Label(
        win,
        text="✅ PERSONAS AUTORIZADAS",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    formulario = ttk.LabelFrame(
        win,
        text="Datos de autorización",
        padding=15
    )
    formulario.pack(
        fill="x",
        padx=15
    )

    departamentos = obtener_departamentos()

    mapa = {}

    for d in departamentos:
        texto = f"{d[1]} | Torre {d[2]} | {d[3]}"
        mapa[texto] = d[0]

    ttk.Label(
        formulario,
        text="Departamento:"
    ).grid(row=0, column=0, padx=5, pady=5)

    combo_departamento = ttk.Combobox(
        formulario,
        values=list(mapa.keys()),
        state="readonly",
        width=32
    )
    combo_departamento.grid(row=0, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Nombre:"
    ).grid(row=0, column=2, padx=5)

    entrada_nombre = ttk.Entry(
        formulario,
        width=25
    )
    entrada_nombre.grid(row=0, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Apellido:"
    ).grid(row=1, column=0, padx=5, pady=5)

    entrada_apellido = ttk.Entry(
        formulario,
        width=25
    )
    entrada_apellido.grid(row=1, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Teléfono:"
    ).grid(row=1, column=2, padx=5)

    entrada_telefono = ttk.Entry(
        formulario,
        width=25
    )
    entrada_telefono.grid(row=1, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Tipo:"
    ).grid(row=2, column=0, padx=5, pady=5)

    combo_tipo = ttk.Combobox(
        formulario,
        values=[
            "Visita",
            "Familiar",
            "Proveedor",
            "Servicio",
            "Otro"
        ],
        state="readonly",
        width=22
    )
    combo_tipo.set("Visita")
    combo_tipo.grid(row=2, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Vigencia:"
    ).grid(row=2, column=2, padx=5)

    entrada_vigencia = ttk.Entry(
        formulario,
        width=25
    )
    entrada_vigencia.grid(row=2, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Estado:"
    ).grid(row=3, column=0, padx=5, pady=5)

    combo_estado = ttk.Combobox(
        formulario,
        values=["Activo", "Inactivo"],
        state="readonly",
        width=22
    )
    combo_estado.set("Activo")
    combo_estado.grid(row=3, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Observaciones:"
    ).grid(row=3, column=2, padx=5)

    entrada_observaciones = ttk.Entry(
        formulario,
        width=25
    )
    entrada_observaciones.grid(row=3, column=3, padx=5)

    tabla = ttk.Treeview(
        win,
        columns=(
            "ID",
            "Departamento",
            "Nombre",
            "Apellido",
            "Tipo",
            "Vigencia",
            "Estado"
        ),
        show="headings"
    )

    for columna in (
        "ID",
        "Departamento",
        "Nombre",
        "Apellido",
        "Tipo",
        "Vigencia",
        "Estado"
    ):
        tabla.heading(
            columna,
            text=columna
        )
        tabla.column(
            columna,
            anchor="center",
            width=145
        )

    tabla.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    id_editando = [None]

    def cargar():

        limpiar_treeview(tabla)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                a.id,
                d.departamento,
                a.nombre,
                a.apellido,
                a.tipo_autorizacion,
                a.vigencia,
                a.estado
            FROM autorizados a
            INNER JOIN departamentos d
                ON d.id = a.departamento_id
            ORDER BY a.id DESC
        """)

        registros = cursor.fetchall()
        conexion.close()

        for registro in registros:
            tabla.insert(
                "",
                tk.END,
                values=registro
            )

    def limpiar():

        combo_departamento.set("")
        entrada_nombre.delete(0, tk.END)
        entrada_apellido.delete(0, tk.END)
        entrada_telefono.delete(0, tk.END)
        combo_tipo.set("Visita")
        entrada_vigencia.delete(0, tk.END)
        combo_estado.set("Activo")
        entrada_observaciones.delete(0, tk.END)

        id_editando[0] = None

    def editar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Autorizados",
                "Selecciona una persona."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                departamento_id,
                nombre,
                apellido,
                telefono,
                tipo_autorizacion,
                vigencia,
                observaciones,
                estado
            FROM autorizados
            WHERE id = ?
        """, (datos[0],))

        registro = cursor.fetchone()
        conexion.close()

        if not registro:
            return

        id_editando[0] = datos[0]

        for texto, valor in mapa.items():
            if valor == registro[0]:
                combo_departamento.set(texto)
                break

        entrada_nombre.delete(0, tk.END)
        entrada_nombre.insert(0, registro[1])

        entrada_apellido.delete(0, tk.END)
        entrada_apellido.insert(0, registro[2])

        entrada_telefono.delete(0, tk.END)
        entrada_telefono.insert(0, registro[3] or "")

        combo_tipo.set(registro[4])

        entrada_vigencia.delete(0, tk.END)
        entrada_vigencia.insert(0, registro[5] or "")

        entrada_observaciones.delete(0, tk.END)
        entrada_observaciones.insert(
            0,
            registro[6] or ""
        )

        combo_estado.set(registro[7])

    def guardar():

        departamento = combo_departamento.get()
        nombre = entrada_nombre.get().strip()
        apellido = entrada_apellido.get().strip()
        telefono = entrada_telefono.get().strip()
        tipo = combo_tipo.get()
        vigencia = entrada_vigencia.get().strip()
        observaciones = entrada_observaciones.get().strip()
        estado = combo_estado.get()

        if not departamento:
            messagebox.showwarning(
                "Autorizados",
                "Selecciona un departamento."
            )
            return

        if not nombre or not apellido:
            messagebox.showwarning(
                "Autorizados",
                "Nombre y apellido son obligatorios."
            )
            return

        departamento_id = mapa[departamento]

        conexion = conectar()
        cursor = conexion.cursor()

        if id_editando[0] is None:

            cursor.execute("""
                INSERT INTO autorizados
                (
                    departamento_id,
                    nombre,
                    apellido,
                    telefono,
                    tipo_autorizacion,
                    vigencia,
                    observaciones,
                    estado
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                departamento_id,
                nombre,
                apellido,
                telefono,
                tipo,
                vigencia,
                observaciones,
                estado
            ))

            accion = "Alta de autorizado"

        else:

            cursor.execute("""
                UPDATE autorizados
                SET departamento_id = ?,
                    nombre = ?,
                    apellido = ?,
                    telefono = ?,
                    tipo_autorizacion = ?,
                    vigencia = ?,
                    observaciones = ?,
                    estado = ?
                WHERE id = ?
            """, (
                departamento_id,
                nombre,
                apellido,
                telefono,
                tipo,
                vigencia,
                observaciones,
                estado,
                id_editando[0]
            ))

            accion = "Edición de autorizado"

        conexion.commit()
        conexion.close()

        registrar_accion(
            accion,
            departamento,
            nombre,
            apellido
        )

        limpiar()
        cargar()

    def eliminar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Autorizados",
                "Selecciona una persona."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        if not messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar a {datos[2]} {datos[3]}?"
        ):
            return

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute(
            "DELETE FROM autorizados WHERE id = ?",
            (datos[0],)
        )

        conexion.commit()
        conexion.close()

        registrar_accion(
            "Eliminación de autorizado",
            datos[1],
            datos[2],
            datos[3]
        )

        cargar()

    botones = ttk.Frame(win)
    botones.pack(fill="x", padx=15, pady=10)

    ttk.Button(
        botones,
        text="GUARDAR",
        command=guardar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="EDITAR",
        command=editar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="ELIMINAR",
        command=eliminar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="LIMPIAR",
        command=limpiar
    ).pack(side="left", padx=5)

    cargar()


# =========================================================
# RESTRINGIDOS
# =========================================================

def abrir_restringidos():

    win = tk.Toplevel(ventana)
    win.title("Personas restringidas")
    win.geometry("1150x750")

    ttk.Label(
        win,
        text="🚫 PERSONAS RESTRINGIDAS",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    formulario = ttk.LabelFrame(
        win,
        text="Datos de restricción",
        padding=15
    )
    formulario.pack(
        fill="x",
        padx=15
    )

    departamentos = obtener_departamentos()

    mapa = {
        "Sin departamento": None
    }

    for d in departamentos:
        texto = f"{d[1]} | Torre {d[2]} | {d[3]}"
        mapa[texto] = d[0]

    ttk.Label(
        formulario,
        text="Departamento:"
    ).grid(row=0, column=0, padx=5, pady=5)

    combo_departamento = ttk.Combobox(
        formulario,
        values=list(mapa.keys()),
        state="readonly",
        width=32
    )
    combo_departamento.set("Sin departamento")
    combo_departamento.grid(row=0, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Nombre:"
    ).grid(row=0, column=2, padx=5)

    entrada_nombre = ttk.Entry(
        formulario,
        width=25
    )
    entrada_nombre.grid(row=0, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Apellido:"
    ).grid(row=1, column=0, padx=5, pady=5)

    entrada_apellido = ttk.Entry(
        formulario,
        width=25
    )
    entrada_apellido.grid(row=1, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Restricción:"
    ).grid(row=1, column=2, padx=5)

    combo_tipo = ttk.Combobox(
        formulario,
        values=[
            "Acceso restringido",
            "Prohibición de ingreso",
            "Restricción temporal"
        ],
        state="readonly",
        width=22
    )
    combo_tipo.set("Acceso restringido")
    combo_tipo.grid(row=1, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Fecha inicio:"
    ).grid(row=2, column=0, padx=5, pady=5)

    entrada_inicio = ttk.Entry(
        formulario,
        width=25
    )
    entrada_inicio.grid(row=2, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Fecha fin:"
    ).grid(row=2, column=2, padx=5)

    entrada_fin = ttk.Entry(
        formulario,
        width=25
    )
    entrada_fin.grid(row=2, column=3, padx=5)

    ttk.Label(
        formulario,
        text="Activo:"
    ).grid(row=3, column=0, padx=5, pady=5)

    combo_activo = ttk.Combobox(
        formulario,
        values=["Sí", "No"],
        state="readonly",
        width=22
    )
    combo_activo.set("Sí")
    combo_activo.grid(row=3, column=1, padx=5)

    ttk.Label(
        formulario,
        text="Observaciones:"
    ).grid(row=3, column=2, padx=5)

    entrada_observaciones = ttk.Entry(
        formulario,
        width=25
    )
    entrada_observaciones.grid(row=3, column=3, padx=5)

    tabla = ttk.Treeview(
        win,
        columns=(
            "ID",
            "Departamento",
            "Nombre",
            "Apellido",
            "Restricción",
            "Inicio",
            "Fin",
            "Activo"
        ),
        show="headings"
    )

    for columna in (
        "ID",
        "Departamento",
        "Nombre",
        "Apellido",
        "Restricción",
        "Inicio",
        "Fin",
        "Activo"
    ):
        tabla.heading(
            columna,
            text=columna
        )
        tabla.column(
            columna,
            anchor="center",
            width=130
        )

    tabla.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    id_editando = [None]

    def cargar():

        limpiar_treeview(tabla)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                r.id,
                COALESCE(d.departamento, 'Ninguno'),
                r.nombre,
                r.apellido,
                r.tipo_restriccion,
                r.fecha_inicio,
                r.fecha_fin,
                r.activo
            FROM restringidos r
            LEFT JOIN departamentos d
                ON d.id = r.departamento_id
            ORDER BY r.id DESC
        """)

        registros = cursor.fetchall()
        conexion.close()

        for registro in registros:

            item = tabla.insert(
                "",
                tk.END,
                values=registro
            )

            if registro[7] == "Sí":
                tabla.item(
                    item,
                    tags=("restringido",)
                )

        tabla.tag_configure(
            "restringido",
            background="#ffdddd"
        )

    def limpiar():

        combo_departamento.set("Sin departamento")
        entrada_nombre.delete(0, tk.END)
        entrada_apellido.delete(0, tk.END)
        combo_tipo.set("Acceso restringido")
        entrada_inicio.delete(0, tk.END)
        entrada_fin.delete(0, tk.END)
        combo_activo.set("Sí")
        entrada_observaciones.delete(0, tk.END)

        id_editando[0] = None

    def editar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Restringidos",
                "Selecciona una persona."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                departamento_id,
                nombre,
                apellido,
                tipo_restriccion,
                fecha_inicio,
                fecha_fin,
                observaciones,
                activo
            FROM restringidos
            WHERE id = ?
        """, (datos[0],))

        registro = cursor.fetchone()
        conexion.close()

        if not registro:
            return

        id_editando[0] = datos[0]

        departamento_id = registro[0]

        for texto, valor in mapa.items():
            if valor == departamento_id:
                combo_departamento.set(texto)
                break

        entrada_nombre.delete(0, tk.END)
        entrada_nombre.insert(0, registro[1])

        entrada_apellido.delete(0, tk.END)
        entrada_apellido.insert(0, registro[2])

        combo_tipo.set(registro[3])

        entrada_inicio.delete(0, tk.END)
        entrada_inicio.insert(
            0,
            registro[4] or ""
        )

        entrada_fin.delete(0, tk.END)
        entrada_fin.insert(
            0,
            registro[5] or ""
        )

        entrada_observaciones.delete(0, tk.END)
        entrada_observaciones.insert(
            0,
            registro[6] or ""
        )

        combo_activo.set(registro[7])

    def guardar():

        departamento = combo_departamento.get()
        nombre = entrada_nombre.get().strip()
        apellido = entrada_apellido.get().strip()
        tipo = combo_tipo.get()
        inicio = entrada_inicio.get().strip()
        fin = entrada_fin.get().strip()
        activo = combo_activo.get()
        observaciones = entrada_observaciones.get().strip()

        if not nombre or not apellido:
            messagebox.showwarning(
                "Restringidos",
                "Nombre y apellido son obligatorios."
            )
            return

        departamento_id = mapa.get(
            departamento
        )

        conexion = conectar()
        cursor = conexion.cursor()

        if id_editando[0] is None:

            cursor.execute("""
                INSERT INTO restringidos
                (
                    departamento_id,
                    nombre,
                    apellido,
                    tipo_restriccion,
                    fecha_inicio,
                    fecha_fin,
                    observaciones,
                    activo
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                departamento_id,
                nombre,
                apellido,
                tipo,
                inicio,
                fin,
                observaciones,
                activo
            ))

            accion = "Alta de restringido"

        else:

            cursor.execute("""
                UPDATE restringidos
                SET departamento_id = ?,
                    nombre = ?,
                    apellido = ?,
                    tipo_restriccion = ?,
                    fecha_inicio = ?,
                    fecha_fin = ?,
                    observaciones = ?,
                    activo = ?
                WHERE id = ?
            """, (
                departamento_id,
                nombre,
                apellido,
                tipo,
                inicio,
                fin,
                observaciones,
                activo,
                id_editando[0]
            ))

            accion = "Edición de restringido"

        conexion.commit()
        conexion.close()

        registrar_accion(
            accion,
            departamento,
            nombre,
            apellido
        )

        limpiar()
        cargar()

        if activo == "Sí":
            messagebox.showwarning(
                "⚠️ ALERTA",
                f"PERSONA RESTRINGIDA\n\n"
                f"{nombre} {apellido}\n\n"
                f"Tipo: {tipo}"
            )

    def eliminar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Restringidos",
                "Selecciona una persona."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        if not messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar la restricción de "
            f"{datos[2]} {datos[3]}?"
        ):
            return

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute(
            "DELETE FROM restringidos WHERE id = ?",
            (datos[0],)
        )

        conexion.commit()
        conexion.close()

        registrar_accion(
            "Eliminación de restringido",
            datos[1],
            datos[2],
            datos[3]
        )

        cargar()

    def mostrar_alerta():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Alerta",
                "Selecciona una persona restringida."
            )
            return

        datos = tabla.item(
            seleccion[0]
        )["values"]

        if datos[7] != "Sí":
            messagebox.showinfo(
                "Restricción",
                "Esta restricción está inactiva."
            )
            return

        messagebox.showwarning(
            "🚨 ALERTA DE ACCESO",
            f"PERSONA RESTRINGIDA\n\n"
            f"Nombre: {datos[2]} {datos[3]}\n"
            f"Departamento: {datos[1]}\n"
            f"Restricción: {datos[4]}\n"
            f"Inicio: {datos[5]}\n"
            f"Fin: {datos[6]}"
        )

    botones = ttk.Frame(win)
    botones.pack(fill="x", padx=15, pady=10)

    ttk.Button(
        botones,
        text="GUARDAR",
        command=guardar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="EDITAR",
        command=editar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="ELIMINAR",
        command=eliminar
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="🚨 VER ALERTA",
        command=mostrar_alerta
    ).pack(side="left", padx=5)

    ttk.Button(
        botones,
        text="LIMPIAR",
        command=limpiar
    ).pack(side="left", padx=5)

    cargar()


# =========================================================
# BÚSQUEDA GLOBAL
# =========================================================

def busqueda_global():

    win = tk.Toplevel(ventana)
    win.title("Búsqueda global")
    win.geometry("1200x700")

    ttk.Label(
        win,
        text="🔎 BÚSQUEDA GLOBAL",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    marco = ttk.Frame(win)
    marco.pack(fill="x", padx=15)

    entrada = ttk.Entry(
        marco,
        width=70
    )
    entrada.pack(
        side="left",
        padx=5
    )

    tabla = ttk.Treeview(
        win,
        columns=(
            "Tipo",
            "ID",
            "Nombre",
            "Departamento",
            "Información",
            "Estado"
        ),
        show="headings"
    )

    for columna in (
        "Tipo",
        "ID",
        "Nombre",
        "Departamento",
        "Información",
        "Estado"
    ):
        tabla.heading(
            columna,
            text=columna
        )
        tabla.column(
            columna,
            anchor="center",
            width=180
        )

    tabla.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    def buscar():

        limpiar_treeview(tabla)

        texto = entrada.get().strip()

        if not texto:
            return

        patron = f"%{texto}%"

        conexion = conectar()
        cursor = conexion.cursor()

        # -------------------------------------------------
        # DEPARTAMENTOS
        # -------------------------------------------------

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
        """, (
            patron,
            patron,
            patron,
            patron,
            patron,
            patron
        ))

        for r in cursor.fetchall():

            tabla.insert(
                "",
                tk.END,
                values=(
                    "Departamento",
                    r[0],
                    f"{r[2]} {r[3]}",
                    r[1],
                    f"Torre {r[4]} / Número {r[5]}",
                    r[6]
                )
            )

        # -------------------------------------------------
        # PERSONAS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                p.id,
                p.nombre,
                p.apellido,
                d.departamento,
                p.tipo,
                p.telefono,
                p.estado
            FROM personas p
            INNER JOIN departamentos d
                ON d.id = p.departamento_id
            WHERE p.nombre LIKE ?
               OR p.apellido LIKE ?
               OR p.telefono LIKE ?
               OR p.tipo LIKE ?
               OR p.estado LIKE ?
               OR d.departamento LIKE ?
        """, (
            patron,
            patron,
            patron,
            patron,
            patron,
            patron
        ))

        for r in cursor.fetchall():

            tabla.insert(
                "",
                tk.END,
                values=(
                    "Persona",
                    r[0],
                    f"{r[1]} {r[2]}",
                    r[3],
                    f"{r[4]} / Tel: {r[5] or ''}",
                    r[6]
                )
            )

        # -------------------------------------------------
        # VEHÍCULOS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                v.id,
                v.marca,
                v.modelo,
                v.color,
                v.placas,
                v.estado,
                d.departamento
            FROM vehiculos v
            INNER JOIN departamentos d
                ON d.id = v.departamento_id
            WHERE v.marca LIKE ?
               OR v.modelo LIKE ?
               OR v.color LIKE ?
               OR v.placas LIKE ?
               OR v.estado LIKE ?
               OR d.departamento LIKE ?
        """, (
            patron,
            patron,
            patron,
            patron,
            patron,
            patron
        ))

        for r in cursor.fetchall():

            tabla.insert(
                "",
                tk.END,
                values=(
                    "Vehículo",
                    r[0],
                    f"{r[1]} {r[2]}",
                    r[6],
                    f"{r[3] or ''} / Placas: {r[4]}",
                    r[5]
                )
            )

        # -------------------------------------------------
        # AUTORIZADOS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                a.id,
                a.nombre,
                a.apellido,
                a.telefono,
                a.tipo_autorizacion,
                a.vigencia,
                a.estado,
                d.departamento
            FROM autorizados a
            INNER JOIN departamentos d
                ON d.id = a.departamento_id
            WHERE a.nombre LIKE ?
               OR a.apellido LIKE ?
               OR a.telefono LIKE ?
               OR a.tipo_autorizacion LIKE ?
               OR a.vigencia LIKE ?
               OR a.estado LIKE ?
               OR d.departamento LIKE ?
        """, (
            patron,
            patron,
            patron,
            patron,
            patron,
            patron,
            patron
        ))

        for r in cursor.fetchall():

            tabla.insert(
                "",
                tk.END,
                values=(
                    "Autorizado",
                    r[0],
                    f"{r[1]} {r[2]}",
                    r[7],
                    f"{r[4]} / Vigencia: {r[5] or ''}",
                    r[6]
                )
            )

        # -------------------------------------------------
        # RESTRINGIDOS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                r.id,
                r.nombre,
                r.apellido,
                r.tipo_restriccion,
                r.fecha_inicio,
                r.fecha_fin,
                r.activo,
                COALESCE(d.departamento, 'Ninguno')
            FROM restringidos r
            LEFT JOIN departamentos d
                ON d.id = r.departamento_id
            WHERE r.nombre LIKE ?
               OR r.apellido LIKE ?
               OR r.tipo_restriccion LIKE ?
               OR r.fecha_inicio LIKE ?
               OR r.fecha_fin LIKE ?
               OR r.activo LIKE ?
               OR d.departamento LIKE ?
        """, (
            patron,
            patron,
            patron,
            patron,
            patron,
            patron,
            patron
        ))

        for r in cursor.fetchall():

            item = tabla.insert(
                "",
                tk.END,
                values=(
                    "🚫 RESTRINGIDO",
                    r[0],
                    f"{r[1]} {r[2]}",
                    r[7],
                    f"{r[3]} / {r[4] or ''} - {r[5] or ''}",
                    r[6]
                )
            )

            if r[6] == "Sí":
                tabla.item(
                    item,
                    tags=("restringido",)
                )

        conexion.close()

        tabla.tag_configure(
            "restringido",
            background="#ffcccc"
        )

    ttk.Button(
        marco,
        text="🔎 BUSCAR",
        command=buscar
    ).pack(
        side="left",
        padx=5
    )

    entrada.bind(
        "<Return>",
        lambda event: buscar()
    )


# =========================================================
# HISTORIAL
# =========================================================

def mostrar_historial():

    win = tk.Toplevel(ventana)
    win.title("Historial")
    win.geometry("1100x650")

    ttk.Label(
        win,
        text="📜 HISTORIAL DEL SISTEMA",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    tabla = ttk.Treeview(
        win,
        columns=(
            "ID",
            "Acción",
            "Departamento",
            "Nombre",
            "Apellido",
            "Torre",
            "Número",
            "Fecha"
        ),
        show="headings"
    )

    for columna in (
        "ID",
        "Acción",
        "Departamento",
        "Nombre",
        "Apellido",
        "Torre",
        "Número",
        "Fecha"
    ):
        tabla.heading(
            columna,
            text=columna
        )
        tabla.column(
            columna,
            anchor="center",
            width=130
        )

    tabla.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id,
            accion,
            departamento,
            nombre,
            apellido,
            torre,
            numero,
            fecha_hora
        FROM historial
        ORDER BY id DESC
    """)

    registros = cursor.fetchall()
    conexion.close()

    for registro in registros:
        tabla.insert(
            "",
            tk.END,
            values=registro
        )


# =========================================================
# DEPARTAMENTOS
# =========================================================

def limpiar_departamento():

    entrada_departamento.delete(0, tk.END)
    entrada_nombre.delete(0, tk.END)
    entrada_apellido.delete(0, tk.END)
    entrada_torre.delete(0, tk.END)
    entrada_numero.delete(0, tk.END)

    combo_estado.set("Habilitado")

    if hasattr(ventana, "id_editando"):
        del ventana.id_editando


def cargar_departamentos():

    limpiar_treeview(tabla)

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

    registros = cursor.fetchall()
    conexion.close()

    for registro in registros:
        tabla.insert(
            "",
            tk.END,
            values=registro
        )


def guardar_departamento():

    departamento = entrada_departamento.get().strip()
    nombre = entrada_nombre.get().strip()
    apellido = entrada_apellido.get().strip()
    torre = entrada_torre.get().strip()
    numero = entrada_numero.get().strip()
    estado = combo_estado.get()

    if not departamento or not nombre or not apellido:
        messagebox.showwarning(
            "Departamentos",
            "Departamento, nombre y apellido son obligatorios."
        )
        return

    conexion = conectar()
    cursor = conexion.cursor()

    try:

        cursor.execute("""
            INSERT INTO departamentos
            (
                departamento,
                nombre,
                apellido,
                torre,
                numero,
                habilitado
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            departamento,
            nombre,
            apellido,
            torre,
            numero,
            estado
        ))

        conexion.commit()

    except sqlite3.IntegrityError as error:

        conexion.rollback()

        messagebox.showerror(
            "Base de datos",
            str(error)
        )

        conexion.close()
        return

    conexion.close()

    registrar_accion(
        "Alta de departamento",
        departamento,
        nombre,
        apellido,
        torre,
        numero
    )

    limpiar_departamento()
    cargar_departamentos()

    messagebox.showinfo(
        "Departamentos",
        "Departamento guardado correctamente."
    )


def editar_departamento():

    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Editar",
            "Selecciona un departamento."
        )
        return

    datos = tabla.item(
        seleccion[0]
    )["values"]

    entrada_departamento.delete(0, tk.END)
    entrada_departamento.insert(0, datos[1])

    entrada_nombre.delete(0, tk.END)
    entrada_nombre.insert(0, datos[2])

    entrada_apellido.delete(0, tk.END)
    entrada_apellido.insert(0, datos[3])

    entrada_torre.delete(0, tk.END)
    entrada_torre.insert(0, datos[4])

    entrada_numero.delete(0, tk.END)
    entrada_numero.insert(0, datos[5])

    combo_estado.set(datos[6])

    ventana.id_editando = datos[0]


def guardar_cambios_departamento():

    if not hasattr(ventana, "id_editando"):
        messagebox.showwarning(
            "Editar",
            "Selecciona primero un departamento y presiona EDITAR."
        )
        return

    departamento = entrada_departamento.get().strip()
    nombre = entrada_nombre.get().strip()
    apellido = entrada_apellido.get().strip()
    torre = entrada_torre.get().strip()
    numero = entrada_numero.get().strip()
    estado = combo_estado.get()

    if not departamento or not nombre or not apellido:
        messagebox.showwarning(
            "Departamentos",
            "Completa los campos obligatorios."
        )
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE departamentos
        SET departamento = ?,
            nombre = ?,
            apellido = ?,
            torre = ?,
            numero = ?,
            habilitado = ?
        WHERE id = ?
    """, (
        departamento,
        nombre,
        apellido,
        torre,
        numero,
        estado,
        ventana.id_editando
    ))

    conexion.commit()
    conexion.close()

    registrar_accion(
        "Edición de departamento",
        departamento,
        nombre,
        apellido,
        torre,
        numero
    )

    del ventana.id_editando

    limpiar_departamento()
    cargar_departamentos()

    messagebox.showinfo(
        "Departamentos",
        "Departamento actualizado correctamente."
    )


def eliminar_departamento():

    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Eliminar",
            "Selecciona un departamento."
        )
        return

    datos = tabla.item(
        seleccion[0]
    )["values"]

    if not messagebox.askyesno(
        "Confirmar",
        f"¿Eliminar el departamento {datos[1]}?"
    ):
        return

    conexion = conectar()
    cursor = conexion.cursor()

    try:

        cursor.execute(
            "DELETE FROM departamentos WHERE id = ?",
            (datos[0],)
        )

        conexion.commit()

    except sqlite3.IntegrityError:

        conexion.rollback()

        messagebox.showerror(
            "No se puede eliminar",
            "Este departamento tiene personas, vehículos "
            "u otros registros asociados."
        )

        conexion.close()
        return

    conexion.close()

    registrar_accion(
        "Eliminación de departamento",
        datos[1],
        datos[2],
        datos[3],
        datos[4],
        datos[5]
    )

    cargar_departamentos()

    messagebox.showinfo(
        "Departamentos",
        "Departamento eliminado."
    )


def buscar_departamentos():

    texto = entrada_buscar.get().strip()

    conexion = conectar()
    cursor = conexion.cursor()

    if texto == "":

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

    else:

        patron = f"%{texto}%"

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
            patron,
            patron,
            patron,
            patron,
            patron,
            patron
        ))

    registros = cursor.fetchall()
    conexion.close()

    limpiar_treeview(tabla)

    for registro in registros:
        tabla.insert(
            "",
            tk.END,
            values=registro
        )


# =========================================================
# TEMA OSCURO
# =========================================================

def activar_tema_oscuro():

    global tema_oscuro

    tema_oscuro = True

    ventana.configure(
        bg="#1e1e1e"
    )

    encabezado.configure(
        bg="#111111"
    )

    titulo.configure(
        bg="#111111",
        fg="white"
    )

    subtitulo.configure(
        bg="#111111",
        fg="#cccccc"
    )

    formulario.configure(
        bg="#1e1e1e",
        fg="white"
    )

    busqueda.configure(
        bg="#1e1e1e",
        fg="white"
    )

    marco_tabla.configure(
        bg="#1e1e1e"
    )

    estilo.configure(
        "Treeview",
        background="#252526",
        foreground="white",
        fieldbackground="#252526",
        rowheight=32
    )

    estilo.configure(
        "Treeview.Heading",
        background="#333333",
        foreground="white"
    )

    estilo.map(
        "Treeview",
        background=[
            ("selected", "#555555")
        ],
        foreground=[
            ("selected", "white")
        ]
    )


def activar_tema_claro():

    global tema_oscuro

    tema_oscuro = False

    ventana.configure(
        bg="SystemButtonFace"
    )

    encabezado.configure(
        bg="#17202A"
    )

    titulo.configure(
        bg="#17202A",
        fg="white"
    )

    subtitulo.configure(
        bg="#17202A",
        fg="#D5D8DC"
    )

    formulario.configure(
        bg="SystemButtonFace",
        fg="black"
    )

    busqueda.configure(
        bg="SystemButtonFace",
        fg="black"
    )

    marco_tabla.configure(
        bg="SystemButtonFace"
    )

    estilo.configure(
        "Treeview",
        background="white",
        foreground="black",
        fieldbackground="white",
        rowheight=32
    )

    estilo.configure(
        "Treeview.Heading",
        background="#dddddd",
        foreground="black"
    )


# =========================================================
# MENÚ
# =========================================================

def mostrar_menu():

    menu = tk.Menu(
        ventana,
        tearoff=0
    )

    menu.add_command(
        label="➕ Agregar departamento",
        command=guardar_departamento
    )

    menu.add_command(
        label="✏️ Editar departamento",
        command=editar_departamento
    )

    menu.add_command(
        label="💾 Guardar cambios",
        command=guardar_cambios_departamento
    )

    menu.add_command(
        label="🗑️ Eliminar departamento",
        command=eliminar_departamento
    )

    menu.add_command(
        label="🧹 Limpiar",
        command=limpiar_departamento
    )

    menu.add_command(
        label="🔄 Actualizar",
        command=cargar_departamentos
    )

    menu.add_separator()

    menu.add_command(
        label="👤 Personas / Residentes",
        command=abrir_personas
    )

    menu.add_command(
        label="🚗 Vehículos",
        command=abrir_vehiculos
    )

    menu.add_command(
        label="✅ Personas autorizadas",
        command=abrir_autorizados
    )

    menu.add_command(
        label="🚫 Personas restringidas",
        command=abrir_restringidos
    )

    menu.add_command(
        label="🔎 Búsqueda global",
        command=busqueda_global
    )

    menu.add_separator()

    menu.add_command(
        label="📜 Historial",
        command=mostrar_historial
    )

    menu.add_separator()

    menu.add_command(
        label="🔐 Iniciar sesión",
        command=mostrar_login
    )

    menu.add_command(
        label="🔓 Cerrar sesión",
        command=cerrar_sesion
    )

    menu.add_command(
        label="👥 Usuarios y permisos",
        command=ventana_usuarios
    )

    menu.add_separator()

    menu.add_command(
        label="🌙 Tema oscuro",
        command=activar_tema_oscuro
    )

    menu.add_command(
        label="☀️ Tema claro",
        command=activar_tema_claro
    )

    menu.add_separator()

    menu.add_command(
        label="❌ Salir",
        command=ventana.destroy
    )

    menu.post(
        boton_menu.winfo_rootx(),
        boton_menu.winfo_rooty() +
        boton_menu.winfo_height()
    )


# =========================================================
# VENTANA PRINCIPAL
# =========================================================

ventana = tk.Tk()

ventana.title(
    "Punto de Control"
)

ventana.geometry(
    "1150x750"
)

ventana.minsize(
    950,
    650
)


# =========================================================
# ESTILO
# =========================================================

estilo = ttk.Style()

try:
    estilo.theme_use("clam")
except Exception:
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
    height=90
)

encabezado.pack(
    fill="x"
)

titulo = tk.Label(
    encabezado,
    text="PUNTO DE CONTROL",
    bg="#17202A",
    fg="white",
    font=("Arial", 25, "bold")
)

titulo.pack(
    pady=(12, 0)
)

subtitulo = tk.Label(
    encabezado,
    text="Sistema de administración y control de acceso",
    bg="#17202A",
    fg="#D5D8DC",
    font=("Arial", 10)
)

subtitulo.pack()


etiqueta_usuario = tk.Label(
    encabezado,
    text="Usuario: No iniciado",
    bg="#17202A",
    fg="#D5D8DC",
    font=("Arial", 9)
)

etiqueta_usuario.pack(
    pady=(2, 5)
)


boton_menu = tk.Button(
    encabezado,
    text="⋮",
    bg="#17202A",
    fg="white",
    activebackground="#17202A",
    activeforeground="white",
    font=("Arial", 24, "bold"),
    bd=0,
    relief="flat",
    cursor="hand2",
    command=mostrar_menu
)

boton_menu.place(
    relx=0.97,
    rely=0.5,
    anchor="center"
)


# =========================================================
# FORMULARIO DEPARTAMENTOS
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


def crear_label_entry(
    texto,
    fila,
    columna
):

    tk.Label(
        formulario,
        text=texto
    ).grid(
        row=fila,
        column=columna,
        sticky="w",
        padx=8,
        pady=6
    )


crear_label_entry(
    "Departamento:",
    0,
    0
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


crear_label_entry(
    "Nombre:",
    0,
    2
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


crear_label_entry(
    "Apellido:",
    1,
    0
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


crear_label_entry(
    "Torre:",
    1,
    2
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


crear_label_entry(
    "Número:",
    2,
    0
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


crear_label_entry(
    "Estado:",
    2,
    2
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

combo_estado.set(
    "Habilitado"
)

combo_estado.grid(
    row=2,
    column=3,
    padx=8
)


# =========================================================
# BÚSQUEDA DEPARTAMENTOS
# =========================================================

busqueda = tk.LabelFrame(
    ventana,
    text="  Buscar departamentos  ",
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
    width=70
)

entrada_buscar.pack(
    side="left",
    padx=5
)

boton_buscar = ttk.Button(
    busqueda,
    text="🔎 BUSCAR",
    command=buscar_departamentos
)

boton_buscar.pack(
    side="left",
    padx=5
)

entrada_buscar.bind(
    "<Return>",
    lambda event: buscar_departamentos()
)


# =========================================================
# TABLA PRINCIPAL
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
        width=140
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
# DOBLE CLICK
# =========================================================

def doble_click(event):

    seleccion = tabla.selection()

    if not seleccion:
        return

    editar_departamento()


tabla.bind(
    "<Double-1>",
    doble_click
)


# =========================================================
# CARGAR
# =========================================================

cargar_departamentos()


# =========================================================
# EJECUTAR
# =========================================================

ventana.mainloop()