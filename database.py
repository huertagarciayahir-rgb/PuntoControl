import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).resolve().with_name("punto_control.db")


def conectar():
    conexion = sqlite3.connect(DB_NAME)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            accion TEXT NOT NULL,
            departamento TEXT,
            nombre TEXT,
            apellido TEXT,
            torre TEXT,
            numero TEXT,
            fecha_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departamento_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            tipo TEXT NOT NULL,
            telefono TEXT,
            estado TEXT NOT NULL DEFAULT 'Habilitado',
            observaciones TEXT,
            FOREIGN KEY (departamento_id)
                REFERENCES departamentos(id)
                ON DELETE RESTRICT
        )
    """)
    conexion.commit()
    conexion.close()


def registrar_historial(
    accion,
    departamento,
    nombre,
    apellido,
    torre,
    numero
):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO historial
        (accion, departamento, nombre, apellido, torre, numero)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        accion,
        departamento,
        nombre,
        apellido,
        torre,
        numero
    ))

    conexion.commit()
    conexion.close()
