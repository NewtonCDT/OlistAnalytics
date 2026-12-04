# OlistAnalytics

Proyecto de ingeniería de características y preparación
de datos para la predicción de retrasos logísticos
mediante SQL y Python.

## 1. Objetivo

Construir un dataset preparado para modelamiento
predictivo, utilizando información histórica de pedidos
de comercio electrónico y aplicando técnicas de
transformación y prevención de data leakage.

## 2. Tecnologías utilizadas

- Python
- Pandas
- NumPy
- SQLite
- Scikit-learn
- Joblib
- Git y GitHub
- Visual Studio Code

## 3. Fuente de datos

Brazilian E-Commerce Public Dataset by Olist.

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Licencia del dataset: CC BY-NC-SA 4.0.

Se exploraron nueve archivos CSV con un total de
1.550.922 registros.

### Tablas utilizadas

| Tabla | Registros |
|---|---:|
| Orders | 99.441 |
| Customers | 99.441 |
| Order Items | 112.650 |
| Products | 32.951 |
| Sellers | 3.095 |
| Total | 347.578 |

La unidad de análisis corresponde a una orden de compra.

## 4. Flujo de procesamiento

1. Exploración del dataset.
2. Creación de la base de datos SQLite.
3. Integración relacional mediante SQL.
4. Análisis exploratorio y diagnóstico.
5. Ingeniería de características.
6. Construcción de la variable objetivo.
7. Separación cronológica de conjuntos.
8. Construcción del pipeline de transformación.
9. Exportación de los conjuntos finales.
10. Validación de resultados.

## 5. Ingeniería de características

| Variable derivada | Propósito |
|---|---|
| dia_semana | Patrones semanales |
| mes | Estacionalidad |
| hora_compra | Patrones horarios |
| fin_semana | Comportamiento semanal |
| plazo_estimado_dias | Plazo comprometido |
| valor_total_pedido | Magnitud económica |
| proporcion_flete | Costo logístico relativo |
| entregas_historicas_cliente | Experiencia previa |
| tasa_retraso_cliente | Antecedentes de retrasos |
| cliente_sin_historial | Ausencia de antecedentes |

La variable objetivo se define mediante la diferencia
entre la fecha real y la fecha estimada de entrega.

- 0: entrega sin retraso.
- 1: entrega con retraso.

## 6. Resultados

| Indicador | Resultado |
|---|---:|
| Registros importados a SQLite | 347.578 |
| Órdenes consolidadas | 96.478 |
| Órdenes con objetivo verificable | 96.470 |
| Órdenes excluidas por corte temporal | 5.029 |
| Registros finales | 91.441 |
| Variables derivadas predictoras | 10 |
| Predictores originales | 20 |
| Predictores transformados | 46 |
| Valores nulos finales | 0 |
| Órdenes duplicadas | 0 |
| Órdenes compartidas entre conjuntos | 0 |

### Distribución de conjuntos

| Conjunto | Registros | Distribución |
|---|---:|---:|
| Entrenamiento | 64.429 | 70,46 % |
| Validación | 12.541 | 13,71 % |
| Prueba | 14.471 | 15,83 % |
| Total | 91.441 | 100 % |

## 7. Transformaciones aplicadas

- Imputación numérica por mediana.
- Imputación categórica por moda.
- Imputación de tasa histórica mediante constante.
- One-Hot Encoding.
- StandardScaler.
- Pipeline y ColumnTransformer.

El pipeline se ajustó exclusivamente con los datos
del conjunto de entrenamiento.

## 8. Prevención de data leakage

- Exclusión de variables posteriores a la compra.
- Separación cronológica de los conjuntos.
- Control de disponibilidad temporal de etiquetas.
- Cálculo del historial del cliente utilizando
  entregas completadas antes de cada compra.
- Exclusión de identificadores como predictores.
- Ajuste de transformaciones únicamente con train.

## 9. Instalación de dependencias

```bash
python -m pip install pandas numpy scikit-learn joblib
```

## 10. Secuencia de ejecución

Colocar los archivos CSV originales en el directorio
del proyecto.

```bash
python verificar_dataset.py
python crear_base_datos.py
python dataset_consolidado.py
python analisis_exploratorio.py
python ingenieria_caracteristicas.py
python separacion_dataset.py
python pipeline_transformacion.py
python validacion_final.py
```

## 11. Archivos generados

| Archivo | Contenido |
|---|---|
| olist.db | Base de datos SQLite |
| olist_train_final.csv | Entrenamiento |
| olist_validation_final.csv | Validación |
| olist_test_final.csv | Prueba |
| pipeline_olist.joblib | Pipeline ajustado |

Los archivos CSV y la base de datos SQLite se mantienen
fuera del repositorio y pueden regenerarse mediante
la secuencia de ejecución indicada.

## 12. Alcance y limitaciones

- El proyecto comprende la preparación de datos,
  no el entrenamiento de un modelo predictivo.
- El análisis se limita a órdenes entregadas.
- Existe un desbalance en la variable objetivo.
- La mayoría de las órdenes no dispone de historial
  previo de entregas del cliente.
- Los cortes temporales pueden introducir un sesgo
  hacia pedidos de menor duración.
- Se asume que el plazo estimado y los atributos
  comerciales están disponibles al momento de compra.
- Los valores atípicos plausibles fueron conservados.

## 13. Control de versiones

| Commit | Etapa |
|---|---|
| 36e5adc | Exploración e integración SQL |
| 1ea260e | Análisis exploratorio e ingeniería de características |
| c3585b2 | Separación, pipeline y validación final |

## 14. Desarrollo

Felipe Herrera S | Newton Labs | 2026

Proyecto académico desarrollado en el marco del
Diplomado en Inteligencia Artificial Aplicada a
Entornos Industriales y Logísticos Inteligentes.

Durante el desarrollo utilicé herramientas de
inteligencia artificial como apoyo en correccion,
mejora del código y análisis de errores.

Los scripts fueron ejecutados localmente y sus
resultados fueron verificados.