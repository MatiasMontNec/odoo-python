import os
import xmlrpc.client
from dotenv import load_dotenv

# Cargar variables desde el archivo .env
load_dotenv()

URL = os.getenv("URL", "http://localhost:8069")
DB = os.getenv("DB_NAME")
USER = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")

print(f"Conectando a {URL} | BD: {DB} | Usuario: {USER}...")

try:
    # 1. P-01: Autenticación con el servicio /common
    common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
    uid = common.authenticate(DB, USER, PASSWORD, {})

    if not uid:
        print("❌ Fallo de autenticación. Verifica DB_NAME, EMAIL o PASSWORD en tu .env")
        exit()

    print(f"✅ Autenticación exitosa en Odoo. User ID (UID): {uid}\n")

    # 2. P-02: Lectura de inventario/productos con /object
    models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object")

    # Traer hasta 10 productos que estén marcados para venta
    products = models.execute_kw(
        DB, uid, PASSWORD,
        'product.product', 'search_read',
        [[['sale_ok', '=', True]]],
        {
            'fields': ['id', 'name', 'default_code', 'list_price', 'qty_available'],
            'limit': 10
        }
    )

    print(f"📦 Inventario disponible ({len(products)} productos hallados):\n" + "-"*60)
    for p in products:
        sku = p.get('default_code') or 'SIN-SKU'
        print(f"• [{sku}] {p['name']} | Precio: ${p['list_price']} | Stock Actual: {p['qty_available']} unid.")

except Exception as e:
    print(f"❌ Error al conectar con Odoo: {e}")