import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "olist.db")

df = pd.read_sql_query(
    "SELECT * FROM dataset_consolidado",
    conexion
)

print("=" * 65)
print("OLIST | INGENIERIA DE CARACTERISTICAS")
print("=" * 65)

# 01 - Conversion de fechas

fechas = [
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for columna in fechas:
    df[columna] = pd.to_datetime(
        df[columna], errors="coerce"
    )

# 02 - Registros con objetivo verificable

registros_iniciales = len(df)

df = df.dropna(subset=fechas).copy()

descartados = registros_iniciales - len(df)

# 03 - Variables temporales

compra = df["order_purchase_timestamp"]

df["dia_semana"] = compra.dt.day_of_week
df["mes"] = compra.dt.month
df["hora_compra"] = compra.dt.hour

df["fin_semana"] = (
    df["dia_semana"] >= 5
).astype(int)

# 04 - Variables logisticas

df["plazo_estimado_dias"] = (
    df["order_estimated_delivery_date"].dt.normalize()
    - compra.dt.normalize()
).dt.days

df["plazo_real_dias"] = (
    df["order_delivered_customer_date"].dt.normalize()
    - compra.dt.normalize()
).dt.days

df["diferencia_entrega_dias"] = (
    df["plazo_real_dias"]
    - df["plazo_estimado_dias"]
)

df["retraso"] = (
    df["diferencia_entrega_dias"] > 0
).astype(int)

df["valor_total_pedido"] = (
    df["valor_productos"] + df["valor_flete"]
)

df["proporcion_flete"] = (
    df["valor_flete"]
    / df["valor_total_pedido"].replace(0, np.nan)
)

# 05 - Tratamiento de pesos invalidos

for columna in ["peso_total_g", "peso_promedio_g"]:
    df.loc[df[columna] <= 0, columna] = np.nan

# 06 - Historial disponible antes de cada compra

df = df.sort_values(
    ["order_purchase_timestamp", "order_id"]
).reset_index(drop=True)

historial = df[[
    "customer_unique_id",
    "order_delivered_customer_date",
    "retraso"
]].copy()

historial = historial.sort_values(
    "order_delivered_customer_date"
)

grupo = historial.groupby("customer_unique_id")

historial["entregas_historicas_cliente"] = (
    grupo.cumcount() + 1
)

historial["retrasos_historicos"] = (
    grupo["retraso"].cumsum()
)

historial["tasa_retraso_cliente"] = (
    historial["retrasos_historicos"]
    / historial["entregas_historicas_cliente"]
)

df = pd.merge_asof(
    df.sort_values("order_purchase_timestamp"),
    historial[[
        "customer_unique_id",
        "order_delivered_customer_date",
        "entregas_historicas_cliente",
        "tasa_retraso_cliente"
    ]].sort_values("order_delivered_customer_date"),
    left_on="order_purchase_timestamp",
    right_on="order_delivered_customer_date",
    by="customer_unique_id",
    direction="backward",
    allow_exact_matches=False,
    suffixes=("", "_historica")
)

df["entregas_historicas_cliente"] = (
    df["entregas_historicas_cliente"]
    .fillna(0).astype(int)
)

df["cliente_sin_historial"] = (
    df["entregas_historicas_cliente"] == 0
).astype(int)

df = df.drop(
    columns=["order_delivered_customer_date_historica"]
)

# 07 - Variables generadas

derivadas = [
    "dia_semana",
    "mes",
    "hora_compra",
    "fin_semana",
    "plazo_estimado_dias",
    "valor_total_pedido",
    "proporcion_flete",
    "entregas_historicas_cliente",
    "tasa_retraso_cliente",
    "cliente_sin_historial"
]

print("\n01 - VARIABLES DERIVADAS")

for columna in derivadas:
    print("-", columna)

print("\n02 - MUESTRA DE RESULTADOS")

print(df[derivadas].head().T.to_string())

print("\n03 - DISTRIBUCION DE LA VARIABLE OBJETIVO")

distribucion = df["retraso"].value_counts().sort_index()

resumen = pd.DataFrame({
    "cantidad": distribucion,
    "porcentaje": (
        distribucion / len(df) * 100
    ).round(2)
})

print(resumen.to_string())

# 08 - Validaciones

duplicados = df["order_id"].duplicated().sum()

print("\n04 - VALIDACIONES")

print(f"Registros iniciales: {registros_iniciales:,}")
print(f"Registros descartados: {descartados:,}")
print(f"Registros finales: {len(df):,}")
print(f"Variables derivadas predictoras: {len(derivadas)}")
print(f"Ordenes duplicadas: {duplicados:,}")

print(
    "Clientes sin historial disponible:",
    f"{df['cliente_sin_historial'].sum():,}"
)

print(
    "Tasas historicas faltantes:",
    f"{df['tasa_retraso_cliente'].isna().sum():,}"
)

if duplicados > 0:
    raise ValueError("Existen ordenes duplicadas")

# 09 - Almacenamiento

df.to_sql(
    "dataset_caracteristicas",
    conexion,
    if_exists="replace",
    index=False
)

conexion.close()

print("\n" + "=" * 65)
print("Tabla generada: dataset_caracteristicas")
print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
print("INGENIERIA DE CARACTERISTICAS COMPLETADA")
