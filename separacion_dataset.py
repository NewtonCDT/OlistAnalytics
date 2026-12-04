import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "olist.db")

df = pd.read_sql_query(
    "SELECT * FROM dataset_caracteristicas",
    conexion
)

print("=" * 65)
print("OLIST | SEPARACION CRONOLOGICA DEL DATASET")
print("=" * 65)

# 01 - Ordenamiento cronologico

fechas = [
    "order_purchase_timestamp",
    "order_delivered_customer_date"
]

for columna in fechas:
    df[columna] = pd.to_datetime(df[columna])

df = df.sort_values(
    ["order_purchase_timestamp", "order_id"]
).reset_index(drop=True)

total = len(df)

fecha_val = df.iloc[
    int(total * 0.70)
]["order_purchase_timestamp"]

fecha_test = df.iloc[
    int(total * 0.85)
]["order_purchase_timestamp"]

# 02 - Separacion de conjuntos

compra = df["order_purchase_timestamp"]
entrega = df["order_delivered_customer_date"]

train = df[
    (compra < fecha_val) &
    (entrega < fecha_val)
].copy()

validation = df[
    (compra >= fecha_val) &
    (compra < fecha_test) &
    (entrega < fecha_test)
].copy()

test = df[
    compra >= fecha_test
].copy()

# 03 - Seleccion de variables predictoras

predictoras = [
    "customer_state",
    "cantidad_productos",
    "productos_distintos",
    "cantidad_vendedores",
    "valor_productos",
    "valor_flete",
    "peso_total_g",
    "peso_promedio_g",
    "volumen_total_cm3",
    "estados_vendedores",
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

objetivo = "retraso"

# 04 - Variables excluidas

excluidas = [
    "customer_id",
    "customer_unique_id",
    "order_status",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "plazo_real_dias",
    "diferencia_entrega_dias"
]

print("\n01 - VARIABLES PREDICTORAS")

for variable in predictoras:
    print("-", variable)

print("\n02 - VARIABLES EXCLUIDAS")

for variable in excluidas:
    print("-", variable)

print("\nVariable objetivo:", objetivo)

# 05 - Distribucion de conjuntos

conjuntos = {
    "train": train,
    "validation": validation,
    "test": test
}

total_final = sum(len(datos) for datos in conjuntos.values())

resumen = []

for nombre, datos in conjuntos.items():

    resumen.append({
        "conjunto": nombre,
        "registros": len(datos),
        "retrasos": int(datos[objetivo].sum()),
        "porcentaje_retraso": round(
            datos[objetivo].mean() * 100, 2
        ),
        "distribucion": round(
            len(datos) / total_final * 100, 2
        )
    })

print("\n03 - DISTRIBUCION DE CONJUNTOS")

print(pd.DataFrame(resumen).to_string(index=False))

# 06 - Periodos temporales

print("\n04 - PERIODOS TEMPORALES")

for nombre, datos in conjuntos.items():

    print(f"\nConjunto: {nombre}")

    print(
        "Desde:",
        datos["order_purchase_timestamp"].min()
    )

    print(
        "Hasta:",
        datos["order_purchase_timestamp"].max()
    )

# 07 - Validaciones

ids_train = set(train["order_id"])
ids_val = set(validation["order_id"])
ids_test = set(test["order_id"])

compartidos = len(
    (ids_train & ids_val) |
    (ids_train & ids_test) |
    (ids_val & ids_test)
)

control_temporal = (
    train["order_purchase_timestamp"].max()
    < validation["order_purchase_timestamp"].min()
    and
    validation["order_purchase_timestamp"].max()
    < test["order_purchase_timestamp"].min()
)

control_etiquetas = (
    train["order_delivered_customer_date"].max()
    < fecha_val
    and
    validation["order_delivered_customer_date"].max()
    < fecha_test
)

if compartidos > 0 or not control_temporal or not control_etiquetas:
    raise ValueError("Error en la separacion temporal")

print("\n05 - VALIDACIONES")

print(f"Registros originales: {total:,}")
print(f"Registros finales: {total_final:,}")
print(f"Registros excluidos por corte temporal: {total - total_final:,}")
print(f"Variables predictoras: {len(predictoras)}")
print(f"Ordenes compartidas: {compartidos}")
print("Separacion cronologica: OK")
print("Disponibilidad temporal de etiquetas: OK")

# 08 - Almacenamiento

for nombre, datos in conjuntos.items():

    salida = datos[
        ["order_id"] + predictoras + [objetivo]
    ].copy()

    salida.to_sql(
        f"dataset_{nombre}",
        conexion,
        if_exists="replace",
        index=False
    )

conexion.close()

print("\n" + "=" * 65)
print("Tablas generadas:")
print("- dataset_train")
print("- dataset_validation")
print("- dataset_test")

print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
print("SEPARACION DEL DATASET COMPLETADA")
