import sqlite3

DB_NAME = 'punto_control.db'

def crear_base_datos():
    conexion = sqlite3.connect(DB_NAME)
    cursor = conexion.cursor()
    cursor.execute ('''
        CREATE TABLE IF NOT EXISTS departamento(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero TEXT NOT NULL,
        torre TEXT,
        estado TEXT,
        observaciones TEXT,
        )
    ''')

    conexion.commit()
    conexion.close()
    
    
def agregar_departamento(numero, torre, estado, observaciones):
    conexion = sqlite3.connect(DB_NAME)
    cursor = conexion.cursor()

    cursor.execute (
        '''      
        INSERT or IGNORE INTO departamento 
        (numero, torre, estado, observaciones)
        VALUES (?, ?, ?, ?)''', 
        (numero, torre, estado, observaciones)
    )

    conexion.commit()
    conexion.close()


def buscar_departamento(numero):
    conexion = sqlite3.connect(DB_NAME)
    cursor = conexion.cursor()

    cursor.execute(
        '''
        SELECT numero, torre, estado, observaciones
        FROM departamento
        WHERE numero = ?
        ''',
        (numero,)
    )

    resultado = cursor.fetchone()
    conexion.close()
    return resultado
    
def crear_base_datos():
    conexion = sqlite3.connect(DB_NAME)
    cursor = conexion.cursor()
    cursor.execute ('''
        CREATE TABLE IF NOT EXISTS departamento(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero TEXT NOT NULL,
        torre TEXT,
        estado TEXT,
        observaciones TEXT
        )
    ''')

    conexion.commit()
    conexion.close()

crear_base_datos()
agregar_departamento("204",
    "Torre 1",
    "habitado",
    "Departamento de prueba"
)
print(buscar_departamento("204"))

        