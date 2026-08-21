import sys
import subprocess

def ejecutar_paso(nombre_script):
    print(f"\n==================================================")
    print(f"🚀 Ejecutando: {nombre_script}")
    print(f"==================================================")
    resultado = subprocess.run([sys.executable, nombre_script])
    if resultado.returncode != 0:
        print(f"❌ Error en la ejecución de {nombre_script}")
        sys.exit(1)

if __name__ == "__main__":
    print("🌟 INICIANDO POE - INTEGRACIÓN ODOO & MIDDLEWARE (TW LOGÍSTICA)")
    
    ejecutar_paso("1_autenticacion_y_lectura.py")
    ejecutar_paso("2_crear_y_actualizar.py")
    ejecutar_paso("3_eliminar_duplicados.py")
    ejecutar_paso("4_ordenes_de_venta.py")
    ejecutar_paso("5_alertas_slack.py")
    
    print("\n==================================================")
    print("✅ PIPELINE FINALIZADO CON ÉXITO")
    print("==================================================")