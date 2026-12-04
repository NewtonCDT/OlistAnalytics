import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "olist.db")

print("=" * 65)
print("OLIST | CONSOLIDACION DEL DATASET")
print("=" * 65)

consulta = """
WITH resumen_productos AS (

    SELECT
        oi.order_id,
        COUNT(*) AS cantidad_productos,
        COUNT(DISTINCT oi.product_id) AS productos_distintos,
        COUNT(DISTINCT oi.seller_id) AS cantidad_vendedores,
        SUM(oi.price) AS valor_productos,
        SUM(oi.freight_value) AS valor_flete,
        SUM(p.product_weight_g) AS peso_total_g,
        AVG(p.product_weight_g) AS peso_promedio_g,
        SUM(
            p.product_length_cm *
            p.product_height_cm *
            p.product_width_cm
        ) AS volumen_total_cm3,
        COUNT(DISTINCT s.seller_state) AS estados_vendedores

    FROM order_items AS oi

    LEFT JOIN products AS p
        ON oi.product_id = p.product_id

    LEFT JOIN sellers AS s
        ON oi.seller_id = s.seller_id

    GROUP BY oi.order_id
)

SELECT
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    c.customer_state,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    r.cantidad_productos,
    r.productos_distintos,
    r.cantidad_vendedores,
    r.valor_productos,
    r.valor_flete,
    r.peso_total_g,
    r.peso_promedio_g,
    r.volumen_total_cm3,
    r.estados_vendedores

FROM orders AS o

LEFT JOIN customers AS c
    ON o.customer_id = c.customer_id

LEFT JOIN resumen_productos AS r
    ON o.order_id = r.order_id

WHERE o.order_status = 'delivered'
"""

df = pd.read_sql_query(consulta, conexion)

ordenes_entregadas = conexion.execute("""
    SELECT COUNT(*)
    FROM orders
    WHERE order_status = 'delivered'
""").fetchone()[0]

duplicados = df["order_id"].duplicated().sum()
ordenes_nulas = df["order_id"].isna().sum()

print("\n01 - MUESTRA DEL DATASET")
print(df[[
    "order_id",
    "customer_state",
    "cantidad_productos",
    "valor_productos",
    "valor_flete"
]].head().to_string(index=False))

print("\n02 - COLUMNAS DEL DATASET")

for columna in df.columns:
    print("-", columna)

print("\n03 - VALIDACION RELACIONAL")

print(f"Ordenes entregadas: {ordenes_entregadas:,}")
print(f"Registros consolidados: {len(df):,}")
print(f"Ordenes unicas: {df['order_id'].nunique():,}")
print(f"Ordenes duplicadas: {duplicados:,}")
print(f"Identificadores nulos: {ordenes_nulas:,}")
print(f"Columnas: {len(df.columns)}")

if (
    len(df) != ordenes_entregadas
    or duplicados > 0
    or ordenes_nulas > 0
):
    conexion.close()
    raise ValueError("Error de integridad del dataset")

df.to_sql(
    "dataset_consolidado",
    conexion,
    if_exists="replace",
    index=False
)

conexion.close()

fin = time.perf_counter()

print("\n04 - RESULTADO FINAL")
print("Tabla generada: dataset_consolidado")
print("Validacion relacional: OK")
print(f"Tiempo: {fin - inicio:.2f} segundos")
print("=" * 65)
print("CONSOLIDACION COMPLETADA")
