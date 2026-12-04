import pandas as pd
from pathlib import Path

ruta = Path(__file__).resolve().parent
archivos = sorted(ruta.glob("*.csv"))

print("=" * 65)
print("OLIST | EXPLORACION INICIAL DEL DATASET")
print("=" * 65)

total_registros = 0

for archivo in archivos:

    df = pd.read_csv(archivo)

    print(f"\nARCHIVO: {archivo.name}")
    print(f"Registros: {len(df):,}")
    print(f"Columnas: {len(df.columns)}")

    print("\nColumnas y tipos de datos:")
    print(df.dtypes.to_string())

    total_registros += len(df)

    print("-" * 65)

print(f"\nArchivos analizados: {len(archivos)}")
print(f"Total de registros: {total_registros:,}")
print("=" * 65)
print("EXPLORACION INICIAL COMPLETADA")
