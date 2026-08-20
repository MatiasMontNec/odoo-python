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
# I-01: Buscar Cliente y Producto
# -------------------------------------------------------------
# 1. Buscar un cliente existente en 'res.partner'
clientes = models.execute_kw(
    DB, uid, PASSWORD,
    'res.partner', 'search_read',
    [[['customer_rank', '>', 0]]],
    {'fields': ['id', 'name'], 'limit': 1}
)

if not clientes:
    # Si no hay cliente de prueba, usamos el contacto con ID 1 (Administrator)
    cliente_id = 1
    cliente_nombre = "Cliente Demo General"
else:
    cliente_id = clientes[0]['id']
    cliente_nombre = clientes[0]['name']

print(f"👤 Cliente asignado: '{cliente_nombre}' (ID: {cliente_id})")

# 2. Buscar nuestro producto activo 'TW-PAL-001'
productos = models.execute_kw(
    DB, uid, PASSWORD,
    'product.product', 'search_read',
    [[['default_code', '=', 'TW-PAL-001']]],
    {'fields': ['id', 'name', 'list_price']}
)

if not productos:
    print("❌ No se encontró el producto TW-PAL-001. Asegúrate de haberlo creado.")
    exit()

product_id = productos[0]['id']
precio_unitario = productos[0]['list_price']

print(f"📦 Producto a vender: '{productos[0]['name']}' | Precio Unitario: ${precio_unitario}")

# -------------------------------------------------------------
# I-02: Crear la Orden de Venta (sale.order) con sus líneas
# -------------------------------------------------------------
# Estructura del pedido
pedido_payload = {
    'partner_id': cliente_id,
    'order_line': [
        (0, 0, {
            'product_id': product_id,
            'product_uom_qty': 10.0, # Vendemos 10 unidades
            'price_unit': precio_unitario
        })
    ]
}

# Crear la orden en borrador (Estado: 'draft')
order_id = models.execute_kw(
    DB, uid, PASSWORD,
    'sale.order', 'create',
    [pedido_payload]
)

print(f"📄 Orden de Venta borrador creada exitosamente (ID: {order_id})")

# -------------------------------------------------------------
# Confirmar la orden (Pasa a estado 'sale' y genera la orden de despacho)
# -------------------------------------------------------------
models.execute_kw(
    DB, uid, PASSWORD,
    'sale.order', 'action_confirm',
    [[order_id]]
)

print(f"✅ Orden de Venta ID {order_id} CONFIRMADA. Se ha generado la reserva de 10 unidades en inventario.")