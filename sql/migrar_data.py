import os
import psycopg2
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
df = pd.read_csv("invoices_clean.csv")

# Conexión
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cur = conn.cursor()

# 1. Cargar dim_cliente
clientes = df[["customer_id", "customer_name"]].drop_duplicates(subset=["customer_id"])

for _, row in clientes.iterrows():
    cur.execute("""
        INSERT INTO dim_cliente (customer_id, customer_name)
        VALUES (%s, %s)
        ON CONFLICT (customer_id) DO NOTHING
    """, (row["customer_id"], row["customer_name"]))

# 2. Cargar dim_item
items = df[["item_description"]].drop_duplicates()

for _, row in items.iterrows():
    cur.execute("""
        INSERT INTO dim_item (item_description)
        VALUES (%s)
        ON CONFLICT (item_description) DO NOTHING
    """, (row["item_description"],))

# 3. Cargar dim_status
statuses = df[["status"]].drop_duplicates()

for _, row in statuses.iterrows():
    cur.execute("""
        INSERT INTO dim_status (status)
        VALUES (%s)
        ON CONFLICT (status) DO NOTHING
    """, (row["status"],))

# 4. Cargar dim_fecha
fechas = df[["issue_date"]].dropna().drop_duplicates()
fechas["issue_date"] = pd.to_datetime(fechas["issue_date"])

for _, row in fechas.iterrows():
    fecha = row["issue_date"]
    cur.execute("""
        INSERT INTO dim_fecha (fecha_completa, anio, mes, dia, trimestre, nombre_mes)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (fecha_completa) DO NOTHING
    """, (
        fecha.date(),
        fecha.year,
        fecha.month,
        fecha.day,
        (fecha.month - 1) // 3 + 1,
        fecha.strftime("%B")
    ))

# 5. Cargar fact_ventas — recuperamos los IDs generados por las dimensiones
for _, row in df.iterrows():

    # Obtener IDs de cada dimensión
    cur.execute("SELECT dim_cliente_id FROM dim_cliente WHERE customer_id = %s", (row["customer_id"],))
    cliente_id = cur.fetchone()

    cur.execute("SELECT dim_item_id FROM dim_item WHERE item_description = %s", (row["item_description"],))
    item_id = cur.fetchone()

    cur.execute("SELECT dim_status_id FROM dim_status WHERE status = %s", (row["status"],))
    status_id = cur.fetchone()

    fecha_id = None
    if pd.notna(row["issue_date"]):
        cur.execute("SELECT dim_fecha_id FROM dim_fecha WHERE fecha_completa = %s", (row["issue_date"],))
        fecha_id = cur.fetchone()

    cur.execute("""
        INSERT INTO fact_ventas (invoice_id, dim_cliente_id, dim_item_id, dim_status_id, dim_fecha_id, qty, unit_price, total)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (invoice_id) DO NOTHING
    """, (
        row["invoice_id"],
        cliente_id[0] if cliente_id else None,
        item_id[0],
        status_id[0],
        fecha_id[0] if fecha_id else None,
        row["qty"],
        row["unit_price"],
        row["total"]
    ))

conn.commit()
cur.close()
conn.close()
print("Carga completada")