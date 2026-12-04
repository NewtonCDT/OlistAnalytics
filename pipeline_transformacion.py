import sqlite3
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "olist.db")

print("=" * 65)
print("OLIST | PIPELINE DE TRANSFORMACION")
print("=" * 65)

# 01 - Carga de conjuntos

conjuntos = {}

for nombre in ["train", "validation", "test"]:

    conjuntos[nombre] = pd.read_sql_query(
        f"SELECT * FROM dataset_{nombre}",
        conexion
    )

# 02 - Identificacion de variables

objetivo = "retraso"
identificador = "order_id"

predictoras = [
    columna for columna in conjuntos["train"].columns
    if columna not in [objetivo, identificador]
]

categoricas = ["customer_state"]

historicas = ["tasa_retraso_cliente"]

numericas = [
    columna for columna in predictoras
    if columna not in categoricas + historicas
]

# 03 - Definicion de transformaciones

pipeline_numerico = Pipeline([
    ("imputacion", SimpleImputer(strategy="median")),
    ("escalamiento", StandardScaler())
])

pipeline_categorico = Pipeline([
    ("imputacion", SimpleImputer(strategy="most_frequent")),
    ("codificacion", OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    ))
])

pipeline_historico = Pipeline([
    ("imputacion", SimpleImputer(
        strategy="constant",
        fill_value=0
    ))
])

pipeline = Pipeline([
    ("transformacion", ColumnTransformer([
        ("numericas", pipeline_numerico, numericas),
        ("categoricas", pipeline_categorico, categoricas),
        ("historicas", pipeline_historico, historicas)
    ]))
])

# 04 - Ajuste exclusivo con entrenamiento

X_train = conjuntos["train"][predictoras]

pipeline.fit(X_train)

columnas_finales = (
    pipeline.named_steps["transformacion"]
    .get_feature_names_out()
)

print("\n01 - AJUSTE DEL PIPELINE")

print(f"Registros de ajuste: {len(X_train):,}")
print("Ajuste exclusivo con entrenamiento: OK")

print("\n02 - TRANSFORMACIONES APLICADAS")

print("- Imputacion numerica por mediana")
print("- Imputacion categorica por moda")
print("- Imputacion historica por constante")
print("- One-Hot Encoding")
print("- StandardScaler")

print("\n03 - VARIABLES TRANSFORMADAS")

for columna in columnas_finales:
    print("-", columna)

# 05 - Transformacion y exportacion

resumen = []

for nombre, datos in conjuntos.items():

    print(f"\nProcesando {nombre}...")

    X = datos[predictoras]
    y = datos[objetivo]

    transformado = pipeline.transform(X)

    if not np.isfinite(transformado).all():
        raise ValueError("Existen valores no finitos")

    resultado = pd.DataFrame(
        transformado,
        columns=columnas_finales
    )

    resultado.insert(
        0,
        identificador,
        datos[identificador].to_numpy()
    )

    resultado[objetivo] = y.to_numpy()

    if len(resultado) != len(datos):
        raise ValueError("Perdida de registros")

    archivo = ruta / f"olist_{nombre}_final.csv"

    resultado.to_csv(archivo, index=False)

    resumen.append({
        "conjunto": nombre,
        "registros": len(resultado),
        "predictores": len(columnas_finales),
        "faltantes": int(resultado.isna().sum().sum()),
        "duplicados": int(
            resultado[identificador].duplicated().sum()
        )
    })

    print(f"Registros transformados: {len(resultado):,}")
    print(f"Archivo generado: {archivo.name}")

# 06 - Almacenamiento del pipeline

joblib.dump(
    pipeline,
    ruta / "pipeline_olist.joblib"
)

conexion.close()

# 07 - Resumen final

print("\n04 - RESUMEN FINAL")

print(pd.DataFrame(resumen).to_string(index=False))

print("\n05 - VALIDACIONES")

print("Ajuste exclusivo con entrenamiento: OK")
print("Conservacion de registros: OK")
print("Ausencia de valores no finitos: OK")
print("Pipeline almacenado: OK")

print("\n" + "=" * 65)
print(f"Predictores originales: {len(predictoras)}")
print(f"Predictores finales: {len(columnas_finales)}")
print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
print("PIPELINE DE TRANSFORMACION COMPLETADO")
