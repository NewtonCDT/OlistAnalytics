import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
base_datos = ruta / "olist.db"

tablas = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv"
}

print("=" * 65)
print("OLIST | CREACION DE BASE DE DATOS SQLITE")
print("=" * 65)

conexion = sqlite3.connect(base_datos)

total_registros = 0

for tabla, archivo in tablas.items():

    df = pd.read_csv(ruta / archivo)

    df.to_sql(
        tabla,
        conexion,
        if_exists="replace",
        index=False
    )

    registros_sql = conexion.execute(
        f"SELECT COUNT(*) FROM {tabla}"
    ).fetchone()[0]

    estado = "OK" if registros_sql == len(df) else "ERROR"

    print(f"\nTabla: {tabla}")
    print(f"Registros CSV: {len(df):,}")
    print(f"Registros SQLite: {registros_sql:,}")
    print(f"Estado: {estado}")

    total_registros += registros_sql

conexion.close()

fin = time.perf_counter()

print("\n" + "=" * 65)
print("RESUMEN DE IMPORTACION")
print("=" * 65)

print(f"Tablas importadas: {len(tablas)}")
print(f"Total de registros: {total_registros:,}")
print(f"Archivo: {base_datos.name}")
print(f"Tamano: {base_datos.stat().st_size / 1024**2:.2f} MiB")
print(f"Tiempo: {fin - inicio:.2f} segundos")

print("IMPORTACION COMPLETADA")
