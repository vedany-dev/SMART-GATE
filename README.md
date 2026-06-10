# 🛡️ SMART-GATE | IA Security Core

Sistema integral de Control de Acceso Biométrico desarrollado con algoritmos de Inteligencia Artificial (Visión Computacional) y una arquitectura de servidor web asíncrono. Diseñado para auditar ingresos, gestionar credenciales y ejecutar protocolos de seguridad automatizados con un enfoque institucional.

## 🚀 Arquitectura Tecnológica

El ecosistema está dividido en tres capas principales que operan en tiempo real:

* **Motor Biométrico (IA):** Implementación de Reconocimiento Facial mediante el algoritmo LBPH (Local Binary Patterns Histograms) utilizando **OpenCV**.
* **Persistencia de Datos:** Base de datos relacional construida en **SQLite**, encargada de almacenar registros de auditoría y capturar evidencia fotográfica en formato BLOB.
* **Dashboard Web (Backend/Frontend):** Servidor asíncrono ultrarrápido desarrollado con **FastAPI** y **Uvicorn**, acoplado a una interfaz gráfica responsiva construida con **Jinja2** y **Bootstrap 5**.

## ⚙️ Características Principales

- **Identificación Biométrica en Tiempo Real:** Reconocimiento de usuarios autorizados mediante feed de video continuo.
- **Protocolo de Intrusos (Anti-Spoofing):** Alerta automática ante rostros no reconocidos, incluyendo captura y almacenamiento instantáneo de evidencia fotográfica.
- **Panel de Auditoría Web:** Dashboard institucional con KPIs dinámicos y tabla de logs que se sincroniza automáticamente sin necesidad de recargar la página.
- **Cooldown de Accesos:** Sistema lógico de temporización para evitar inundación de registros (spam) en la base de datos por un mismo usuario.

## 🛠️ Instalación y Puesta en Marcha

Para desplegar este sistema en un entorno local, sigue el orden de ejecución a continuación:

### 1. Entrenar el Modelo de IA

2. Inicializar la Base de Datos

Construye la estructura relacional y registra las credenciales cifradas.
Bash

python gestion_db.py

3. Encender el Servidor Web (Terminal 1)

Despliega el dashboard asíncrono para el monitoreo.
Bash

python servidor_web.py

    🌐 El panel estará disponible en: http://localhost:8000

4. Activar el Escáner de Seguridad (Terminal 2)

Inicia el feed de vigilancia en paralelo al servidor web.
Bash

python smart_gate_core.py

Desarrollado como proyecto de despliegue arquitectónico para el dominio de Inteligencia Artificial y arquitecturas Backend.


Una vez que pegues este texto en el archivo `README.md`, solo debes ejecutar el ciclo de guardado en tu terminal (`git add .`, `git commit -m "docs: Agregado README profesional"` y `git push`). Al actualizar tu página de GitHub, este formato se convertirá automáticamente en una presentación visual súper elegante justo debajo de tus archivos.
Prepara el entorno capturando las muestras biométricas iniciales.
```bash
python entrenador_lbph.py
