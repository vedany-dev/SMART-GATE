import cv2
import time
from gestion_db import GestorBaseDatos

class MotorReconocimiento:
    """Integra la cámara, el modelo LBPH y la base de datos relacional."""
    
    def __init__(self):
        # 1. Conectamos con la base de datos
        self.db = GestorBaseDatos()
        
        # 2. Cargamos el detector de rostros (Haar Cascades)
        ruta_haarcascade = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(ruta_haarcascade)
        
        # 3. Cargamos el cerebro matemático (LBPH)
        self.reconocedor = cv2.face.LBPHFaceRecognizer_create()
        self.reconocedor.read("modelo_lbph.yml")
        
        # 4. Cargamos los nombres de los usuarios entrenados
        self.etiquetas = self._cargar_etiquetas()
        
        self.camara = cv2.VideoCapture(0)
        self.ultimo_registro = 0
        self.cooldown = 5.0  # Control de cooldown (5 segundos)

    def _cargar_etiquetas(self):
        """Lee el diccionario de nombres generados en el Paso 1."""
        etiquetas = {}
        with open("etiquetas_usuarios.txt", "r") as f:
            for linea in f:
                id_num, nombre = linea.strip().split(",")
                etiquetas[int(id_num)] = nombre
        return etiquetas

    def ejecutar(self):
        print("=== Iniciando Smart-Gate: Escáner Biométrico ===")
        print("Presiona la tecla 'q' en la ventana de video para apagar el sistema.")

        while True:
            lectura_exitosa, frame = self.camara.read()
            if not lectura_exitosa:
                break

            frame_gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rostros = self.face_cascade.detectMultiScale(frame_gris, scaleFactor=1.2, minNeighbors=5)

            for (x, y, ancho, alto) in rostros:
                rostro_recortado = frame_gris[y:y+alto, x:x+ancho]
                
                # El modelo predice quién es y qué tan seguro está
                # OJO: En LBPH, una confianza menor significa MAYOR similitud (es una distancia matemática)
                id_predicho, confianza = self.reconocedor.predict(rostro_recortado)

                # Umbral de confianza: Si es menor a 75, asume que eres tú
                if confianza < 75:
                    nombre = self.etiquetas.get(id_predicho, "Desconocido")
                    color_caja = (0, 255, 0)  # Verde: Acceso permitido
                    estado = "PERMITIDO"
                    evento = f"Acceso biométrico autorizado para: {nombre}"
                else:
                    nombre = "INTRUSO"
                    color_caja = (0, 0, 255)  # Rojo: Acceso denegado
                    estado = "DENEGADO"
                    evento = "Intento de acceso no autorizado."

                # Dibujar recuadro e información en pantalla
                cv2.rectangle(frame, (x, y), (x + ancho, y + alto), color_caja, 2)
                cv2.putText(frame, f"{nombre} ({int(confianza)})", (x, y - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_caja, 2)

                # Lógica de Cooldown y Persistencia
                tiempo_actual = time.time()
                if tiempo_actual - self.ultimo_registro > self.cooldown:
                    foto_bytes = None
                    
                    if estado == "DENEGADO":
                        # PROTOCOLO DE INTRUSOS: Extraer evidencia visual
                        print("🚨 [ALERTA] Rostro desconocido. Guardando evidencia visual...")
                        _, buffer = cv2.imencode('.jpg', rostro_recortado)
                        foto_bytes = buffer.tobytes()
                    else:
                        print(f"✅ [ACCESO] {nombre} reconocido exitosamente.")
                        
                    # Guardar en SQLite
                    self.db.registrar_acceso(evento, estado, usuario_id=None, foto_bytes=foto_bytes)
                    self.ultimo_registro = tiempo_actual

            cv2.imshow('Smart-Gate: Control de Acceso', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.camara.release()
        cv2.destroyAllWindows()
        print("=== Sistema apagado de forma segura ===")

if __name__ == "__main__":
    sistema = MotorReconocimiento()
    sistema.ejecutar()