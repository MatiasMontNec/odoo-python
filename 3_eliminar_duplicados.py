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

skus_a_desactivar = ['TW-PAL-002', 'TW-PAL-003']

# 1. Buscar los productos objetivo
productos = models.execute_kw(
    DB, uid, PASSWORD,
    'product.product', 'search_read',
    [[['default_code', 'in', skus_a_desactivar]]],
    {'fields': ['id', 'name', 'default_code']}
)

if not productos:
    print("ℹ️ No se encontraron productos activos con los SKUs indicados.")
    exit()

print(f"🔎 Se encontraron {len(productos)} productos para archivar:\n")

for p in productos:
    product_id = p['id']
    sku = p['default_code']

    # 2. Desactivar/Archivar el producto mediante el método 'write'
    try:
        models.execute_kw(
            DB, uid, PASSWORD,
            'product.product', 'write',
            [[product_id], {'active': False}]
        )
        print(f"📦 Producto [{sku}] (ID: {product_id}) archivado correctamente.")
    except Exception as e:
        print(f"❌ Error al archivar [{sku}]: {e}")

print("\n✨ Limpieza terminada. Los productos duplicados ya no aparecerán en el catálogo activo.")