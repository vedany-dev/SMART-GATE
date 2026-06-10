import sqlite3
import bcrypt
from datetime import datetime

class GestorBaseDatos:
    """Clase orientada a objetos para manejar la persistencia relacional y el CRUD de Smart-Gate."""
    
    def __init__(self, db_name="smart_gate.db"):
        self.db_name = db_name
        self._crear_esquema()

    def _conectar(self):
        """Método privado para abrir la conexión y activar las claves foráneas."""
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = 1") # Activa la relación entre tablas
        return conn

    def _crear_esquema(self):
        """Diseño del Modelo Entidad-Relación (DER) del proyecto."""
        conn = self._conectar()
        cursor = conn.cursor()
        
        # Tabla 1: Usuarios (Credenciales y datos biométricos lógicos)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            rol TEXT DEFAULT 'USUARIO',
            fecha_registro TEXT NOT NULL
        )
        """)
        
        # Tabla 2: Logs de Acceso (Historial y Protocolo de Intrusos)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs_acceso (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            timestamp TEXT NOT NULL,
            evento TEXT NOT NULL,
            estado TEXT NOT NULL,
            imagen_rostro BLOB,
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
        )
        """)
        
        conn.commit()
        conn.close()

    # ==========================================
    # OPERACIONES CRUD Y SEGURIDAD
    # ==========================================

    def crear_usuario(self, nombre, password_plana, rol="USUARIO"):
        """[C]RUD: Crea un nuevo usuario encriptando su contraseña."""
        # Encriptamos la contraseña con bcrypt
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password_plana.encode('utf-8'), salt)
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            conn = self._conectar()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO usuarios (nombre, password_hash, rol, fecha_registro) VALUES (?, ?, ?, ?)",
                           (nombre, password_hash, rol, fecha_actual))
            conn.commit()
            print(f"[ÉXITO] Usuario '{nombre}' registrado correctamente en el sistema.")
        except sqlite3.IntegrityError:
            print(f"[ERROR] El usuario '{nombre}' ya existe en la base de datos.")
        finally:
            conn.close()

    def obtener_usuarios(self):
        """C[R]UD: Lee y retorna todos los usuarios registrados."""
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, rol, fecha_registro FROM usuarios")
        usuarios = cursor.fetchall()
        conn.close()
        return usuarios

    def eliminar_usuario(self, id_usuario):
        """CRU[D]: Elimina un usuario del sistema biométrico."""
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE id = ?", (id_usuario,))
        conn.commit()
        conn.close()
        print(f"[AUDITORÍA] Usuario con ID {id_usuario} eliminado del sistema.")

    def verificar_login(self, nombre, password_plana):
        """Valida las credenciales comparando el hash de seguridad."""
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id, password_hash, rol FROM usuarios WHERE nombre = ?", (nombre,))
        resultado = cursor.fetchone()
        conn.close()
        
        if resultado:
            id_usuario, hash_guardado, rol = resultado
            # Verificamos si la contraseña coincide con el hash
            if bcrypt.checkpw(password_plana.encode('utf-8'), hash_guardado):
                return {"id": id_usuario, "nombre": nombre, "rol": rol}
        return None

    # ==========================================
    # PERSISTENCIA DE CONTROL DE ACCESO
    # ==========================================

    def registrar_acceso(self, evento, estado, usuario_id=None, foto_bytes=None):
        """Registra el historial. Implementa el protocolo de intrusos si estado es 'DENEGADO'."""
        timestamp_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self._conectar()
        cursor = conn.cursor()
        
        query = "INSERT INTO logs_acceso (usuario_id, timestamp, evento, estado, imagen_rostro) VALUES (?, ?, ?, ?, ?)"
        cursor.execute(query, (usuario_id, timestamp_actual, evento, estado, foto_bytes))
        
        conn.commit()
        conn.close()


# === PRUEBA UNITARIA DEL CRUD ===
if __name__ == "__main__":
    db = GestorBaseDatos()
    print("=== Inicializando Smart-Gate DB ===")
    
    # 1. Creamos tu usuario administrador (el nombre debe coincidir EXACTAMENTE 
    # con el nombre de la carpeta de fotos que creaste en el Paso 1)
    db.crear_usuario("Vedany", "admin123", "ADMINISTRADOR")
    
    # 2. Verificamos que se pueda leer (Read)
    usuarios = db.obtener_usuarios()
    print("\n[INFO] Usuarios en el sistema:")
    for u in usuarios:
        print(f"ID: {u[0]} | Nombre: {u[1]} | Rol: {u[2]}")
        
    # 3. Probamos el sistema de Login
    print("\n[INFO] Probando Login de seguridad...")
    login = db.verificar_login("Vedany", "admin123")
    if login:
        print(f"✅ Acceso concedido. Bienvenido {login['nombre']}.")
    else:
        print("❌ Acceso denegado. Credenciales incorrectas.")