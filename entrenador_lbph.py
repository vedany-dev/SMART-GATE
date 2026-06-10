import cv2
import os
import numpy as np

class MotorBiometrico:
    """Clase encargada de la recolección de datos faciales y entrenamiento del algoritmo LBPH."""
    
    def __init__(self, ruta_dataset="dataset"):
        self.ruta_dataset = ruta_dataset
        # Cargamos el detector básico (Haar Cascades)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        # Inicializamos el reconocedor avanzado (LBPH)
        self.reconocedor = cv2.face.LBPHFaceRecognizer_create()
        
        # Creamos la carpeta principal del dataset si no existe
        if not os.path.exists(self.ruta_dataset):
            os.makedirs(self.ruta_dataset)

    def recolectar_muestras(self, nombre_usuario, num_muestras=200):
        """Activa la cámara, detecta el rostro y guarda un lote de fotografías."""
        ruta_usuario = os.path.join(self.ruta_dataset, nombre_usuario)
        if not os.path.exists(ruta_usuario):
            os.makedirs(ruta_usuario)
            
        camara = cv2.VideoCapture(0)
        contador = 0
        
        print(f"\n[INFO] Iniciando captura para el usuario: '{nombre_usuario}'.")
        print("[INFO] Mira fijamente a la cámara y mueve ligeramente la cabeza...")
        
        while True:
            lectura_exitosa, frame = camara.read()
            if not lectura_exitosa: 
                break
                
            frame_gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rostros = self.face_cascade.detectMultiScale(frame_gris, scaleFactor=1.2, minNeighbors=5)
            
            for (x, y, ancho, alto) in rostros:
                # Dibujamos un cuadro visual y guardamos solo el recorte del rostro
                cv2.rectangle(frame, (x, y), (x + ancho, y + alto), (0, 255, 0), 2)
                contador += 1
                rostro_recortado = frame_gris[y:y+alto, x:x+ancho]
                cv2.imwrite(f"{ruta_usuario}/rostro_{contador}.jpg", rostro_recortado)
                
                cv2.imshow('Smart-Gate: Recoleccion de Datos', frame)
            
            # Detenemos si llega a la meta o si presionas 'q'
            if cv2.waitKey(1) & 0xFF == ord('q') or contador >= num_muestras:
                break
                
        camara.release()
        cv2.destroyAllWindows()
        print(f"[ÉXITO] Se capturaron {contador} muestras biométricas de {nombre_usuario}.")

    def entrenar_modelo_ia(self):
        """Lee todas las fotos recolectadas, entrena el modelo LBPH y genera el archivo .yml."""
        print("\n[INFO] Procesando imágenes y entrenando el modelo LBPH. Esto tomará unos segundos...")
        datos_rostros = []
        ids_usuarios = []
        
        carpetas_usuarios = os.listdir(self.ruta_dataset)
        
        for id_numerico, nombre_usuario in enumerate(carpetas_usuarios):
            ruta_usuario = os.path.join(self.ruta_dataset, nombre_usuario)
            
            for nombre_archivo in os.listdir(ruta_usuario):
                ruta_imagen = os.path.join(ruta_usuario, nombre_archivo)
                imagen_gris = cv2.imread(ruta_imagen, cv2.IMREAD_GRAYSCALE)
                
                datos_rostros.append(imagen_gris)
                ids_usuarios.append(id_numerico) # LBPH requiere IDs estrictamente numéricos
        
        # Entrenamos la red con las fotos y sus IDs respectivos
        self.reconocedor.train(datos_rostros, np.array(ids_usuarios))
        
        # Guardamos el "cerebro" matemático
        self.reconocedor.write("modelo_lbph.yml")
        
        # Guardamos un diccionario para saber a quién le pertenece cada ID numérico
        with open("etiquetas_usuarios.txt", "w") as archivo_etiquetas:
            for id_numerico, nombre_usuario in enumerate(carpetas_usuarios):
                archivo_etiquetas.write(f"{id_numerico},{nombre_usuario}\n")
                
        print("[ÉXITO] Modelo entrenado y guardado como 'modelo_lbph.yml'. ¡Listo para usar!")


# === PUNTO DE ENTRADA DEL SCRIPT ===
if __name__ == "__main__":
    motor = MotorBiometrico()
    
    # 1. Pon tu nombre aquí. Toma 200 fotos para tener buena precisión.
    motor.recolectar_muestras(nombre_usuario="Vedany", num_muestras=200)
    
    # 2. Inmediatamente después de tomar las fotos, entrena la IA.
    motor.entrenar_modelo_ia()