from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from database import get_db

app = FastAPI(
    title="Invoices API",
    description="API de análisis de facturas",
    version="1.0.0"
)

# ── models ──────────────────────────────────────────

class VentasPorMes(BaseModel):
    anio: int
    mes: int
    nombre_mes: str
    total_ventas: float
    num_facturas: int

class ClienteTop(BaseModel):
    customer_id: str
    customer_name: str
    total_facturado: float
    num_facturas: int

# ── Endpoints ───────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "Invoices API funcionando"}


@app.get("/ventas/por-mes", summary="Ventas totales por mes")
def ventas_por_mes(db: Session = Depends(get_db)):
    """
    Retorna el total de ventas agrupado por año y mes,
    ordenado cronológicamente.
    """
    query = text("""
        SELECT 
            df.anio,
            df.mes,
            df.nombre_mes,
            SUM(fv.total) AS total_ventas,
            COUNT(fv.invoice_id) AS num_facturas
        FROM fact_ventas fv
        JOIN dim_fecha df ON fv.dim_fecha_id = df.dim_fecha_id
        GROUP BY df.anio, df.mes, df.nombre_mes
        ORDER BY df.anio, df.mes
    """)
    resultado = db.execute(query).fetchall()
    return [VentasPorMes(
        anio=row.anio,
        mes=row.mes,
        nombre_mes=row.nombre_mes,
        total_ventas=float(row.total_ventas),
        num_facturas=row.num_facturas
    ) for row in resultado]


@app.get("/clientes/top5", summary="Top 5 clientes por facturación")
def top5_clientes(db: Session = Depends(get_db)):
    """
    Retorna los 5 clientes con mayor monto total facturado.
    """
    query = text("""
        SELECT 
            dc.customer_id,
            dc.customer_name,
            SUM(fv.total) AS total_facturado,
            COUNT(fv.invoice_id) AS num_facturas
        FROM fact_ventas fv
        JOIN dim_cliente dc ON fv.dim_cliente_id = dc.dim_cliente_id
        GROUP BY dc.customer_id, dc.customer_name
        ORDER BY total_facturado DESC
        LIMIT 5
    """)
    resultado = db.execute(query).fetchall()
    return [ClienteTop(
        customer_id=row.customer_id,
        customer_name=row.customer_name,
        total_facturado=float(row.total_facturado),
        num_facturas=row.num_facturas
    ) for row in resultado]