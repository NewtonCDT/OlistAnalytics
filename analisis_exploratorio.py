import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent

with sqlite3.connect(ruta / "olist.db") as conexion:
    df = pd.read_sql_query(
        "SELECT * FROM dataset_consolidado",
        conexion
    )

print("=" * 65)
print("OLIST | ANALISIS EXPLORATORIO")
print("=" * 65)

# 01 - Variables temporales

temporales = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for columna in temporales:
    df[columna] = pd.to_datetime(
        df[columna],
        errors="coerce"
    )

# 02 - Valores faltantes y tipos de datos

print("\n01 - VALORES FALTANTES Y TIPOS DE DATOS")

resumen = pd.DataFrame({
    "tipo": df.dtypes.astype(str),
    "faltantes": df.isna().sum(),
    "porcentaje": (
        df.isna().mean() * 100
    ).round(2)
})

print(resumen.to_string())

# 03 - Cardinalidad

print("\n02 - CARDINALIDAD DE VARIABLES CATEGORICAS")

categoricas = df.select_dtypes(
    include=["object", "str", "category"]
).columns

for columna in categoricas:
    print(f"{columna}: {df[columna].nunique():,}")

# 04 - Estadisticas descriptivas

print("\n03 - ESTADISTICAS DESCRIPTIVAS")

numericas = df.select_dtypes(include="number")

print(numericas.describe().T.round(2).to_string())

# 05 - Deteccion de valores atipicos mediante IQR

print("\n04 - VALORES ATIPICOS (IQR)")

for columna in numericas.columns:

    q1 = numericas[columna].quantile(0.25)
    q3 = numericas[columna].quantile(0.75)

    iqr = q3 - q1

    inferior = q1 - 1.5 * iqr
    superior = q3 + 1.5 * iqr

    atipicos = (
        (numericas[columna] < inferior) |
        (numericas[columna] > superior)
    ).sum()

    print(f"{columna}: {atipicos:,}")

# 06 - Control de inconsistencias

print("\n05 - CONTROL DE INCONSISTENCIAS")

duplicados = df["order_id"].duplicated().sum()

entregas_anteriores = (
    df["order_delivered_customer_date"] <
    df["order_purchase_timestamp"]
).sum()

estimaciones_anteriores = (
    df["order_estimated_delivery_date"] <
    df["order_purchase_timestamp"]
).sum()

print(f"Ordenes duplicadas: {duplicados:,}")
print(f"Entregas anteriores a compra: {entregas_anteriores:,}")
print(f"Estimaciones anteriores a compra: {estimaciones_anteriores:,}")

# 07 - Riesgos de data leakage

print("\n06 - VARIABLES CON POTENCIAL DATA LEAKAGE")

riesgos = {
    "order_status": "Estado final del pedido",
    "order_approved_at": "Posterior a la compra",
    "order_delivered_carrier_date": "Evento posterior a la compra",
    "order_delivered_customer_date": "Fecha real de entrega"
}

for variable, motivo in riesgos.items():
    print(f"{variable}: {motivo}")

# Resumen final

print("\n" + "=" * 65)
print(f"Registros analizados: {len(df):,}")
print(f"Columnas: {len(df.columns)}")
print(f"Variables numericas: {len(numericas.columns)}")
print(f"Variables categoricas: {len(categoricas)}")
print(f"Variables temporales: {len(temporales)}")
print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
print("ANALISIS EXPLORATORIO COMPLETADO")
