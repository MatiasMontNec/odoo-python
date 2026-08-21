# Proof of Concept: Integración de Middleware Odoo ERP (TW Logística)

Este repositorio contiene una Prueba de Concepto (PoC) en Python para demostrar la integración, manipulación de inventario, ciclo de ventas y alertas automatizadas entre un sistema ERP (**Odoo v17**) y middleware externo mediante protocolo **XML-RPC** y **Webhooks**.

## 🏗️ Arquitectura de la Solución

- **ERP Core:** Odoo 17 Community Edition (desplegado sobre Docker).
- **Base de Datos:** PostgreSQL 15.
- **Backend / Integration Engine:** Python 3.x (`xmlrpc.client`, `requests`, `python-dotenv`).
- **Alerting & Webhooks:** Notificación de stock crítico a canales de mensajería (Slack).

```
[ Sistema Externo / WMS ] ---> XML-RPC ---> [ Odoo 17 ERP ]
                                                  |
                                            Stock Threshold
                                                  |
                                                  v
[ Slack / Webhook Alerting ] <--- HTTP POST <----+
```

## 🛠️ Requisitos e Instalación

### 1. Entorno de Odoo en Docker
```bash
docker-compose up -d
```

### 2. Entorno Virtual Python
```bash
pip install -r requirements.txt
```

### 3. Configuración de Entorno (.env)
Copiar `.env.example` a `.env` y configurar credenciales:
```env
URL=http://localhost:8069
DB_NAME=OdooTest
EMAIL=tu_correo@dominio.com
PASSWORD=tu_password
SLACK_WEBHOOK_URL=[https://webhook.site/tu-id-unico](https://webhook.site/tu-id-unico)
```

## 🚀 Flujo de Ejecución del Pipeline

Puedes ejecutar el pipeline completo usando el orquestador:

```bash
python main.py
```

### Detalle de Módulos Desarrollados:

1. **`1_autenticacion_y_lectura.py`**: Autenticación segura vía `/xmlrpc/2/common` y lectura de inventario activo usando filtros de dominio en Odoo ORM.
2. **`2_crear_y_actualizar.py`**: Creación de productos y asignación dinámica de stock físico (`stock.quant`) detectando la ubicación de bodega interna.
3. **`3_eliminar_duplicados.py`**: Lógica de desarchivado/soft delete (`write({'active': False})`) resguardando la integridad referencial y las reglas de auditoría de inventario.
4. **`4_ordenes_de_venta.py`**: Generación e inserción de órdenes de venta (`sale.order` / `sale.order.line`) con reserva de inventario para despacho.
5. **`5_alertas_slack.py`**: Motor de monitoreo en segundo plano que detecta quiebres de stock y envía alertas formateadas en JSON a Slack.

## 👤 Autor
**Matías Alejandro Montaño Neculqueo**  
Ingeniero en Ejecución en Computación e Informática - USACH  
[LinkedIn](https://www.linkedin.com/in/matias-montano-neculqueo-3bba43364/) | [GitHub](https://github.com/MatiasMontNec)