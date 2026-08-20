import os
import xmlrpc.client
from dotenv import load_dotenv

load_dotenv()

URL = os.getenv("URL", "http://localhost:8069")
DB = os.getenv("DB_NAME")
USER = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")

common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
uid = common.authenticate(DB, USER, PASSWORD, {})
models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)

# -------------------------------------------------------------
# P-03: Crear un nuevo producto en el catálogo
# -------------------------------------------------------------
nuevo_producto = {
    'name': 'Pallet de Madera Certificado TW',
    'default_code': 'TW-PAL-003',
    'list_price': 25000.0,
    'type': 'product',
    'sale_ok': True,
    'purchase_ok': True
}

product_id = models.execute_kw(
    DB, uid, PASSWORD,
    'product.product', 'create',
    [nuevo_producto]
)

print(f"✅ Producto creado exitosamente con ID: {product_id}")

# -------------------------------------------------------------
# P-04: Ajustar el stock inicial del producto creado
# -------------------------------------------------------------
locations = models.execute_kw(
    DB, uid, PASSWORD,
    'stock.location', 'search_read',
    [[['usage', '=', 'internal']]],
    {'fields': ['id', 'name'], 'limit': 1}
)

if not locations:
    print("❌ No se encontró una ubicación de inventario interna.")
    exit()

location_id = locations[0]['id']
print(f"📍 Bodega detectada: '{locations[0]['name']}' (ID: {location_id})")

# Asignación directa de stock a mano ('quantity')
stock_payload = {
    'product_id': product_id,
    'location_id': location_id,
    'quantity': 150.0
}

quant_id = models.execute_kw(
    DB, uid, PASSWORD,
    'stock.quant', 'create',
    [stock_payload]
)

print(f"📦 Stock de 150.0 unidades asignado exitosamente (Quant ID: {quant_id})")