import tkinter as tk
from tkinter import ttk, messagebox

from database import crear_base, conectar, registrar_historial

# =========================================================
# BASE DE DATOS
# =========================================================

crear_base()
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
    registrar_historial(
        "Alta",
        departamento,
        nombre,
        apellido,
        torre,
        numero
    )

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
# HISTORIA
# =========================================================

def mostrar_historia():

    ventana_historia = tk.Toplevel(ventana)

    ventana_historia.title("Historia del sistema")
    ventana_historia.geometry("950x500")
    ventana_historia.minsize(800, 400)

    titulo = tk.Label(
        ventana_historia,
        text="Historial",
        font=("Arial", 20, "bold")
    )
    titulo.pack(pady=15)

    marco = tk.Frame(ventana_historia)
    marco.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    columnas = (
        "ID",
        "Acción",
        "Departamento",
        "Nombre",
        "Apellido",
        "Torre",
        "Número",
        "Fecha y hora"
    )

    tabla_historia = ttk.Treeview(
        marco,
        columns=columnas,
        show="headings"
    )

    for columna in columnas:
        tabla_historia.heading(
            columna,
            text=columna
        )

        tabla_historia.column(
            columna,
            anchor="center",
            width=110
        )

    tabla_historia.column(
        "ID",
        width=50
    )

    tabla_historia.pack(
        side="left",
        fill="both",
        expand=True
    )

    barra = ttk.Scrollbar(
        marco,
        orient="vertical",
        command=tabla_historia.yview
    )

    barra.pack(
        side="right",
        fill="y"
    )

    tabla_historia.configure(
        yscrollcommand=barra.set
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
        tabla_historia.insert(
            "",
            tk.END,
            values=registro
        )
# =========================================================
# INICIO DE SESIÓN
# =========================================================

def mostrar_login():

    ventana_login = tk.Toplevel(ventana)

    ventana_login.title("Inicio de sesión")
    ventana_login.geometry("400x300")
    ventana_login.resizable(False, False)

    titulo = tk.Label(
        ventana_login,
        text="INICIO DE SESIÓN",
        font=("Arial", 20, "bold")
    )
    titulo.pack(pady=20)

    tk.Label(
        ventana_login,
        text="Usuario:"
    ).pack(pady=(10, 5))

    entrada_usuario = ttk.Entry(
        ventana_login,
        width=30
    )
    entrada_usuario.pack()

    tk.Label(
        ventana_login,
        text="Contraseña:"
    ).pack(pady=(10, 5))

    entrada_contrasena = ttk.Entry(
        ventana_login,
        width=30,
        show="*"
    )
    entrada_contrasena.pack()

    def iniciar_sesion():

        usuario = entrada_usuario.get().strip()
        contrasena = entrada_contrasena.get().strip()

        if usuario == "admin" and contrasena == "1234":

            messagebox.showinfo(
                "Inicio de sesión",
                "Inicio de sesión correcto."
            )

            ventana_login.destroy()

        else:

            messagebox.showerror(
                "Error",
                "Usuario o contraseña incorrectos."
            )

    boton_entrar = ttk.Button(
        ventana_login,
        text="🔐 INICIAR SESIÓN",
        command=iniciar_sesion
    )

    boton_entrar.pack(pady=25)
# =========================================================
# TEMA OSCURO
# =========================================================

def activar_tema_oscuro():

    # VENTANA PRINCIPAL
    ventana.configure(
        bg="#1e1e1e"
    )

    # ENCABEZADO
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

    # FORMULARIO
    formulario.configure(
        bg="#1e1e1e",
        fg="white"
    )

    # BUSCADOR
    busqueda.configure(
        bg="#1e1e1e",
        fg="white"
    )

    # MARCO DE LA TABLA
    marco_tabla.configure(
        bg="#1e1e1e"
    )

    # =====================================================
    # ESTILO DE LA TABLA
    # =====================================================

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

    # =====================================================
    # CAMPOS DE TEXTO
    # =====================================================

    estilo.configure(
        "TEntry",
        fieldbackground="#333333",
        foreground="white"
    )

    estilo.configure(
        "TCombobox",
        fieldbackground="#333333",
        foreground="white"
    )

    # =====================================================
    # ETIQUETAS DEL FORMULARIO
    # =====================================================

    for widget in formulario.winfo_children():

        if isinstance(widget, tk.Label):
            widget.configure(
                bg="#1e1e1e",
                fg="white"
            )

    # =====================================================
    # ETIQUETAS DEL BUSCADOR
    # =====================================================

    for widget in busqueda.winfo_children():

        if isinstance(widget, tk.Label):
            widget.configure(
                bg="#1e1e1e",
                fg="white"
            )

    messagebox.showinfo(
        "Tema oscuro",
        "Tema oscuro activado."
    )
    # =========================================================
# EDITAR
# =========================================================

def editar():

    seleccionado = tabla.selection()

    if not seleccionado:
        messagebox.showwarning(
            "Editar",
            "Selecciona un departamento de la tabla."
        )
        return

    item = tabla.item(seleccionado[0])
    valores = item["values"]

    # Cargar datos seleccionados en el formulario
    entrada_departamento.delete(0, tk.END)
    entrada_departamento.insert(0, valores[1])

    entrada_nombre.delete(0, tk.END)
    entrada_nombre.insert(0, valores[2])

    entrada_apellido.delete(0, tk.END)
    entrada_apellido.insert(0, valores[3])

    entrada_torre.delete(0, tk.END)
    entrada_torre.insert(0, valores[4])

    entrada_numero.delete(0, tk.END)
    entrada_numero.insert(0, valores[5])

    combo_estado.set(valores[6])

    # Guardar el ID que estamos editando
    ventana.id_editando = valores[0]

    messagebox.showinfo(
        "Editar",
        "Modifica los datos y después presiona GUARDAR CAMBIOS."
    )
    # =========================================================
# GUARDAR CAMBIOS
# =========================================================

def guardar_cambios():

    if not hasattr(ventana, "id_editando"):
        messagebox.showwarning(
            "Editar",
            "Primero selecciona un departamento y presiona EDITAR."
        )
        return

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
        UPDATE departamentos
        SET
            departamento = ?,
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
        habilitado,
        ventana.id_editando
    ))

    conexion.commit()
    conexion.close()

    registrar_historial(
        "Editados",
        departamento,
        nombre,
        apellido,
        torre,
        numero
    )

    messagebox.showinfo(
        "Actualizado",
        "El departamento fue actualizado correctamente."
    )

    del ventana.id_editando
    limpiar()
    cargar_datos()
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

    try:
        cursor = conexion.cursor()

        cursor.execute(
            "DELETE FROM departamentos WHERE id = ?",
            (id_departamento,)
        )

        conexion.commit()

    except Exception:
        conexion.rollback()

        messagebox.showerror(
            "No se puede eliminar",
            "Este departamento tiene personas o vehículos asociados. "
            "Primero elimina o reasigna esos registros."
        )
        return

    finally:
        conexion.close()

    except Exception:
        conexion.rollback()

        messagebox.showerror(
            "No se puede eliminar",
            "Este departamento tiene personas o vehículos asociados. "
            "Primero elimina o reasigna esos registros."
        )
        return

        finally:
        conexion.close()

        registrar_historial(
        "Eliminación",
        valores[1],
        valores[2],
        valores[3],
        valores[4],
        valores[5]
     )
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
# MENÚ DE TRES PUNTOS
# =========================================================
def abrir_personas():
    seleccionado = tabla.selection()

    if not seleccionado:
        messagebox.showwarning(
            "Personas",
            "Primero selecciona un departamento en la tabla."
        )
        return

    valores = tabla.item(seleccionado[0])["values"]
    departamento_id = valores[0]

    ventana_personas = tk.Toplevel(ventana)
    ventana_personas.title("Personas / Residentes")
    ventana_personas.geometry("700x620")

    tk.Label(
        ventana_personas,
        text=f"Personas del departamento: {valores[1]}",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    formulario_personas = tk.LabelFrame(
        ventana_personas,
        text="Datos de la persona",
        padx=15,
        pady=15
    )
    formulario_personas.pack(fill="x", padx=20, pady=10)

    tk.Label(formulario_personas, text="Nombre:").grid(
        row=0, column=0, sticky="w", padx=5, pady=5
    )
    entrada_nombre_persona = ttk.Entry(formulario_personas, width=30)
    entrada_nombre_persona.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(formulario_personas, text="Apellido:").grid(
        row=1, column=0, sticky="w", padx=5, pady=5
    )
    entrada_apellido_persona = ttk.Entry(formulario_personas, width=30)
    entrada_apellido_persona.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(formulario_personas, text="Tipo:").grid(
        row=2, column=0, sticky="w", padx=5, pady=5
    )
    combo_tipo = ttk.Combobox(
        formulario_personas,
        values=["Propietario", "Residente", "Habitante"],
        state="readonly",
        width=27
    )
    combo_tipo.set("Residente")
    combo_tipo.grid(row=2, column=1, padx=5, pady=5)

    tk.Label(formulario_personas, text="Teléfono:").grid(
        row=3, column=0, sticky="w", padx=5, pady=5
    )
    entrada_telefono = ttk.Entry(formulario_personas, width=30)
    entrada_telefono.grid(row=3, column=1, padx=5, pady=5)

    tk.Label(formulario_personas, text="Estado:").grid(
        row=4, column=0, sticky="w", padx=5, pady=5
    )
    combo_estado_persona = ttk.Combobox(
        formulario_personas,
        values=["Habilitado", "No habilitado"],
        state="readonly",
        width=27
    )
    combo_estado_persona.set("Habilitado")
    combo_estado_persona.grid(row=4, column=1, padx=5, pady=5)

    tk.Label(formulario_personas, text="Observaciones:").grid(
        row=5, column=0, sticky="nw", padx=5, pady=5
    )
    texto_observaciones = tk.Text(
        formulario_personas,
        width=30,
        height=4
    )
    texto_observaciones.grid(row=5, column=1, padx=5, pady=5)

    marco_lista = tk.LabelFrame(
        ventana_personas,
        text="Personas registradas",
        padx=10,
        pady=10
    )
    marco_lista.pack(fill="x", padx=20, pady=10)

    columnas_personas = (
        "ID", "Nombre", "Apellido", "Tipo", "Teléfono", "Estado"
    )

    tabla_personas = ttk.Treeview(
        marco_lista,
        columns=columnas_personas,
        show="headings",
        height=5
    )

    for columna in columnas_personas:
        tabla_personas.heading(columna, text=columna)
        tabla_personas.column(columna, anchor="center", width=110)

    tabla_personas.pack(side="left", fill="both", expand=True)

    barra_personas = ttk.Scrollbar(
        marco_lista,
        orient="vertical",
        command=tabla_personas.yview
    )
    barra_personas.pack(side="right", fill="y")

    tabla_personas.configure(yscrollcommand=barra_personas.set)

    id_persona_editando = None

    def cargar_personas():
        for item in tabla_personas.get_children():
            tabla_personas.delete(item)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, nombre, apellido, tipo, telefono, estado
            FROM personas
            WHERE departamento_id = ?
            ORDER BY id DESC
        """, (departamento_id,))

        personas = cursor.fetchall()
        conexion.close()

        for persona in personas:
            tabla_personas.insert("", tk.END, values=persona)

    def limpiar_formulario_persona():
        entrada_nombre_persona.delete(0, tk.END)
        entrada_apellido_persona.delete(0, tk.END)
        combo_tipo.set("Residente")
        entrada_telefono.delete(0, tk.END)
        combo_estado_persona.set("Habilitado")
        texto_observaciones.delete("1.0", tk.END)

    def editar_persona():
        nonlocal id_persona_editando

        seleccion = tabla_personas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Editar persona",
                "Selecciona una persona de la tabla."
            )
            return

        datos = tabla_personas.item(seleccion[0])["values"]

        conexion = conectar()
        cursor = conexion.cursor()
        cursor.execute("""
            SELECT nombre, apellido, tipo, telefono, estado, observaciones
            FROM personas
            WHERE id = ?
        """, (datos[0],))
        persona = cursor.fetchone()
        conexion.close()

        if not persona:
            messagebox.showerror(
                "Editar persona",
                "No se encontró la persona seleccionada."
            )
            return

        entrada_nombre_persona.delete(0, tk.END)
        entrada_nombre_persona.insert(0, persona[0])
        entrada_apellido_persona.delete(0, tk.END)
        entrada_apellido_persona.insert(0, persona[1])
        combo_tipo.set(persona[2])
        entrada_telefono.delete(0, tk.END)
        entrada_telefono.insert(0, persona[3] or "")
        combo_estado_persona.set(persona[4])
        texto_observaciones.delete("1.0", tk.END)
        texto_observaciones.insert("1.0", persona[5] or "")

        id_persona_editando = datos[0]

    def eliminar_persona():
        nonlocal id_persona_editando
        seleccion = tabla_personas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Eliminar persona",
                "Selecciona una persona de la tabla."
            )
            return

        datos = tabla_personas.item(seleccion[0])["values"]

        if not messagebox.askyesno(
            "Confirmar eliminación",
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

        cargar_personas()
        id_persona_editando = None
        limpiar_formulario_persona()

        messagebox.showinfo(
            "Eliminado",
            "La persona fue eliminada correctamente."
        )

    def guardar_persona():
        nonlocal id_persona_editando

        nombre = entrada_nombre_persona.get().strip()
        apellido = entrada_apellido_persona.get().strip()
        tipo = combo_tipo.get()
        telefono = entrada_telefono.get().strip()
        estado = combo_estado_persona.get()
        observaciones = texto_observaciones.get("1.0", tk.END).strip()

        if not nombre or not apellido:
            messagebox.showwarning(
                "Datos incompletos",
                "Completa nombre y apellido."
            )
            return

        conexion = conectar()
        cursor = conexion.cursor()

        if id_persona_editando is None:
            cursor.execute("""
                INSERT INTO personas
                (departamento_id, nombre, apellido, tipo, telefono, estado, observaciones)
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
            mensaje = "La persona fue guardada correctamente."
        else:
            cursor.execute("""
                UPDATE personas
                SET nombre = ?, apellido = ?, tipo = ?, telefono = ?,
                    estado = ?, observaciones = ?
                WHERE id = ?
            """, (
                nombre,
                apellido,
                tipo,
                telefono,
                estado,
                observaciones,
                id_persona_editando
            ))
            mensaje = "La persona fue actualizada correctamente."

        conexion.commit()
        conexion.close()

        id_persona_editando = None
        limpiar_formulario_persona()

        cargar_personas()

        messagebox.showinfo(
            "Guardado",
            mensaje
        )

    botones_personas = tk.Frame(ventana_personas)
    botones_personas.pack(
        side="bottom",
        fill="x",
        padx=20,
        pady=10
    )

    ttk.Button(
        botones_personas,
        text="GUARDAR PERSONA",
        command=guardar_persona
    ).pack(side="left", padx=5)

    ttk.Button(
        botones_personas,
        text="EDITAR SELECCIONADA",
        command=editar_persona
    ).pack(side="left", padx=5)

    ttk.Button(
        botones_personas,
        text="ELIMINAR SELECCIONADA",
        command=eliminar_persona
    ).pack(side="left", padx=5)

    cargar_personas()

def mostrar_menu(event=None):

    menu = tk.Menu(
        ventana,
        tearoff=0
    )

    menu.add_command(
    label="✏️ Editar",
    command=editar
    )

    menu.add_command(
        label="💾 Guardar cambios",
        command=guardar_cambios
    )
    # BOTONES DEL SISTEMA
    menu.add_command(
        label="➕ Agregar",
        command=agregar
    )

    menu.add_command(
        label="💾 Guardar",
        command=guardar
    )

    menu.add_command(
        label="🗑 Eliminar",
        command=eliminar
    )

    menu.add_command(
        label="🧹 Limpiar",
        command=limpiar
    )

    menu.add_command(
        label="🔄 Actualizar",
        command=cargar_datos
    )

    menu.add_separator()
    menu.add_command(
        label="Personas / Residentes",
        command=abrir_personas
    )

    # OTRAS OPCIONES
    menu.add_command(
        label="📜 Historial",
        command=mostrar_historia
    )

    menu.add_command(
        label="🔐 Inicio de sesión",
        command=mostrar_login
    )

    menu.add_command(
        label="🌙 Tema oscuro",
        command=activar_tema_oscuro
    )

    menu.add_separator()

    menu.add_command(
        label="❌ Salir",
        command=ventana.destroy
    )

    # Mostrar menú debajo de ⋮
    menu.post(
        boton_menu.winfo_rootx(),
        boton_menu.winfo_rooty() + boton_menu.winfo_height()
    )


# =========================================================
# BOTÓN DE TRES PUNTOS
# =========================================================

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

#=============
# Prueba de edicion
#============
