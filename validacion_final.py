import sqlite3
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from itertools import combinations
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent

print("=" * 65)
print("OLIST | VALIDACION FINAL DEL DATASET")
print("=" * 65)

# 01 - Carga de archivos finales

conjuntos = {}

for nombre in ["train", "validation", "test"]:
    conjuntos[nombre] = pd.read_csv(
        ruta / f"olist_{nombre}_final.csv"
    )

pipeline = joblib.load(
    ruta / "pipeline_olist.joblib"
)

predictoras = list(pipeline.get_feature_names_out())

columnas_esperadas = [
    "order_id"
] + predictoras + ["retraso"]

# 02 - Control de estructura y calidad

resumen = []

for nombre, df in conjuntos.items():

    X = df[predictoras]

    resumen.append({
        "conjunto": nombre,
        "registros": len(df),
        "predictores": len(X.columns),
        "nulos": int(df.isna().sum().sum()),
        "duplicados": int(df["order_id"].duplicated().sum()),
        "objetivos_invalidos": int(
            (~df["retraso"].isin([0, 1])).sum()
        ),
        "no_finitos": int(
            (~np.isfinite(X.to_numpy())).sum()
        )
    })

    if list(df.columns) != columnas_esperadas:
        raise ValueError(
            f"Estructura incorrecta en {nombre}"
        )

control = pd.DataFrame(resumen)

print("\n01 - CONTROL DE CALIDAD")

print(control.to_string(index=False))

# 03 - Independencia de conjuntos

compartidos = 0

for a, b in combinations(conjuntos, 2):

    ids_a = set(conjuntos[a]["order_id"])
    ids_b = set(conjuntos[b]["order_id"])

    compartidos += len(ids_a & ids_b)

# 04 - Validacion contra SQLite

registros_sql = 0

with sqlite3.connect(ruta / "olist.db") as conexion:

    for nombre, df in conjuntos.items():

        original = pd.read_sql_query(
            f"SELECT * FROM dataset_{nombre}",
            conexion
        )

        registros_sql += len(original)

        original = original.set_index("order_id")
        original = original.loc[df["order_id"]]

        if not np.array_equal(
            original["retraso"].to_numpy(),
            df["retraso"].to_numpy()
        ):
            raise ValueError("Objetivos modificados")

        muestra = original.head(100)

        recalculado = pipeline.transform(
            muestra[list(pipeline.feature_names_in_)]
        )

        exportado = df[predictoras].head(100).to_numpy()

        if not np.allclose(recalculado, exportado):
            raise ValueError(
                f"Transformacion inconsistente en {nombre}"
            )

# 05 - Control de One-Hot Encoding

columnas_ohe = [
    columna for columna in predictoras
    if columna.startswith("categoricas__")
]

errores_ohe = 0

for df in conjuntos.values():

    valores = df[columnas_ohe]

    errores_ohe += int(
        (~valores.isin([0, 1])).sum().sum()
    )

    errores_ohe += int(
        (valores.sum(axis=1) != 1).sum()
    )

# 06 - Validaciones finales

total = sum(len(df) for df in conjuntos.values())

errores_calidad = control[[
    "nulos",
    "duplicados",
    "objetivos_invalidos",
    "no_finitos"
]].sum().sum()

if (
    errores_calidad > 0
    or compartidos > 0
    or errores_ohe > 0
    or total != registros_sql
):
    raise ValueError("Validacion final incorrecta")

print("\n02 - VALIDACIONES FINALES")

print(f"Registros finales: {total:,}")
print(f"Predictores finales: {len(predictoras)}")
print(f"Ordenes compartidas: {compartidos}")
print(f"Errores One-Hot: {errores_ohe}")

print("Conservacion de registros: OK")
print("Independencia de conjuntos: OK")
print("Estructura de predictores: OK")
print("Variable objetivo: OK")
print("Ausencia de nulos y duplicados: OK")
print("Recuperacion del pipeline: OK")
print("Reproduccion de transformaciones: OK")

# 07 - Archivos de entrega

print("\n03 - ARCHIVOS GENERADOS")

for nombre in conjuntos:

    archivo = ruta / f"olist_{nombre}_final.csv"

    print(
        f"{archivo.name}: "
        f"{archivo.stat().st_size / 1024**2:.2f} MiB"
    )

print("\n" + "=" * 65)
print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
print("VALIDACION FINAL COMPLETADA")
