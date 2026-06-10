from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
import uvicorn
from gestion_db import GestorBaseDatos

# Inicializamos la aplicación y las plantillas
app = FastAPI(title="Vision-Guard API")
templates = Jinja2Templates(directory="templates")
db = GestorBaseDatos()

@app.get("/", response_class=HTMLResponse)
async def panel_auditoria(request: Request):
    """Ruta principal que lee la base de datos y renderiza el Dashboard Institucional."""
    conn = db._conectar()
    cursor = conn.cursor()
    
    # Extraemos los datos. El 'CASE' verifica si hay foto guardada
    cursor.execute("""
        SELECT id, timestamp, evento, estado, 
               CASE WHEN imagen_rostro IS NOT NULL THEN 1 ELSE 0 END as tiene_foto 
        FROM logs_acceso 
        ORDER BY timestamp DESC
    """)
    logs = cursor.fetchall()
    
    # Calculamos las estadísticas dinámicas
    stats = {
        "total_detecciones": len(logs),
        "camaras_activas": 1,
        "estado_red": "Estable"
    }
    
    conn.close()
    
    # AQUÍ ESTÁ LA SOLUCIÓN: Declaramos explícitamente request, name y context
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html", 
        context={
            "request": request, 
            "logs": logs,
            "stats": stats
        }
    )

@app.get("/foto/{log_id}")
async def obtener_fotografia(log_id: int):
    """Ruta dinámica que extrae los bytes de la foto (BLOB) y los sirve como imagen real."""
    conn = db._conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT imagen_rostro FROM logs_acceso WHERE id = ?", (log_id,))
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado and resultado[0]:
        # Devuelve los bytes directamente al navegador
        return Response(content=resultado[0], media_type="image/jpeg")
    
    return Response(status_code=404)

if __name__ == "__main__":
    print("=== Iniciando Servidor Web Vision-Guard ===")
    print("Abre tu navegador y entra a: http://localhost:8000")
    # Ejecutamos el servidor
    uvicorn.run(app, host="0.0.0.0", port=8000)