import os
import xmlrpc.client
import requests
from dotenv import load_dotenv

load_dotenv()

URL = os.getenv("URL", "http://localhost:8069")
DB = os.getenv("DB_NAME")
USER = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")
WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

# -------------------------------------------------------------
# 1. Conexión a Odoo vía XML-RPC
# -------------------------------------------------------------
common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
uid = common.authenticate(DB, USER, PASSWORD, {})
models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)

# Umbral crítico de inventario
STOCK_MINIMO = 20.0

print(f"🔍 Evaluando inventario en Odoo (Umbral mínimo: {STOCK_MINIMO} unid.)...\n")

# 2. Consultar productos activos
productos = models.execute_kw(
    DB, uid, PASSWORD,
    'product.product', 'search_read',
    [[['sale_ok', '=', True]]],
    {'fields': ['id', 'name', 'default_code', 'qty_available', 'list_price']}
)

productos_criticos = []

for p in productos:
    sku = p.get('default_code') or 'SIN-SKU'
    stock = p.get('qty_available', 0)
    
    # Si el stock es menor o igual al umbral mínimo, lo marcamos para alerta
    if stock <= STOCK_MINIMO:
        productos_criticos.append({
            'sku': sku,
            'nombre': p['name'],
            'stock': stock
        })

# -------------------------------------------------------------
# 3. Notificación a Slack vía Webhook
# -------------------------------------------------------------
if not productos_criticos:
    print("✅ Todos los productos tienen stock suficiente. No se enviaron alertas.")
    exit()

print(f"⚠️ Se encontraron {len(productos_criticos)} productos en nivel crítico de stock.")

# Construir el mensaje de alerta para Slack
lineas_alerta = []
for p in productos_criticos:
    lineas_alerta.append(f"• *[{p['sku']}] {p['nombre']}* - Stock Actual: `{p['stock']}` unid.")

mensaje_slack = {
    "text": f"🚨 *ALERTA DE INVENTARIO - TW LOGÍSTICA*\nSe han detectado productos por debajo del umbral mínimo ({STOCK_MINIMO} unidades):\n\n" + "\n".join(lineas_alerta) + "\n\n_Favor gestionar reabastecimiento a la brevedad._"
}

# Enviar petición HTTP POST
if WEBHOOK_URL:
    try:
        response = requests.post(WEBHOOK_URL, json=mensaje_slack)
        if response.status_code in [200, 201]:
            print("📲 Alerta enviada con éxito al webhook de Slack/Notificaciones.")
        else:
            print(f"⚠️ El servidor respondió con código: {response.status_code}")
    except Exception as e:
        print(f"❌ Error al enviar la notificación: {e}")
else:
    print("ℹ️ No se configuró 'SLACK_WEBHOOK_URL' en el .env. Mensaje generado:")
    print(mensaje_slack["text"])