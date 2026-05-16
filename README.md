# Informe del Proyecto: Predict Bad Rate

## Resumen General

Este proyecto desarrolla un flujo de analitica y modelado para estimar riesgo de mora en clientes evaluados mediante informacion de buro centralizado. La logica principal esta organizada en notebooks que recorren el ciclo completo de un modelo de riesgo: entendimiento de datos, preparacion, modelado inicial, optimizacion, seleccion de modelo y generacion de predicciones sobre bases operativas.

El problema se plantea como una clasificacion binaria: identificar clientes que alcanzan una mora relevante despues de haber sido evaluados. La variable objetivo se construye a partir de la maxima mora observada para cada cliente, y en los notebooks de modelado se trabaja principalmente con una definicion de mora mayor o igual a 60 dias.

La informacion base combina variables de buro, variables personales, variables transaccionales y variables externas. Los datos finales de entrenamiento disponibles en el repositorio ya estan procesados en formato Parquet, lo que permite retomar directamente desde la etapa de modelado sin reconstruir todos los insumos raw.

## Flujo del Proyecto

El flujo conceptual del proyecto es:

```text
Datos raw de buro, mora, transacciones y datos personales
        ↓
Entendimiento y revision exploratoria
        ↓
Preparacion y consolidacion de bases
        ↓
Construccion de variable objetivo de mora
        ↓
Entrenamiento inicial de modelos
        ↓
Optimizacion de hiperparametros
        ↓
Seleccion de modelo y umbral
        ↓
Prediccion sobre bases de piloto o rescate
        ↓
Aplicacion de reglas de negocio y exportacion de resultados
```

El repositorio conserva los notebooks de cada etapa, dos datasets procesados de entrenamiento y modulos auxiliares bajo `package/project`.

## Datos y Artefactos

### Datos procesados incluidos

El repositorio incluye los principales artefactos procesados para modelado:

```text
data/staging/centralizado/buro_centralizado_from_data_preparation_with_external_variables.parquet
data/staging/centralizado/maxima_mora_alcanzada_buro_centralizado_with_recent_bureau.parquet
```

El primer archivo contiene la matriz de variables explicativas para clientes de buro centralizado. Tiene variables como fecha de consulta, riesgo score, uso de productos, saldos, limites, exigibles, indicadores de comportamiento y variables externas.

El segundo archivo contiene la variable base de mora, representada como `max_dias_mora`. A partir de esta variable se deriva el target binario usado por los modelos.

Tambien se incluye:

```text
data/Diccionario v29-11-2021.xlsx
```

Este archivo funciona como referencia de diccionario de datos.

### Datos raw esperados

Los notebooks de entendimiento y preparacion esperan archivos raw en rutas como:

```text
data/raw/centralizado/aprobados/
data/raw/centralizado/rechazados/
data/raw/centralizado/piloto/
```

Estos archivos no estan incluidos en el repositorio actual. Por eso, el flujo completo desde cero no se puede reconstruir sin restaurar esos insumos.

### Modelos esperados

Algunos notebooks esperan modelos entrenados en rutas bajo:

```text
models/
```

Por ejemplo:

```text
models/centralizado/seleccionados/icy-sweep-102.joblib
models/pre-seleccionados/ruby-sweep-87.joblib
models/pre-seleccionados/exalted-sweep-19.joblib
```

Estos modelos no estan incluidos. Las etapas de prediccion y parte de la seleccion final dependen de esos artefactos.

## Configuracion del Proyecto

La configuracion general esta centralizada en `params.yaml`. Este archivo define rutas, umbrales y artefactos esperados.

La seccion `centralizado` concentra la configuracion del flujo principal:

```yaml
centralizado:
  folder_raw: data/raw/centralizado/
  folder_raw_aprobados: data/raw/centralizado/aprobados/
  folder_raw_rechazados: data/raw/centralizado/rechazados/
  folder_raw_piloto: data/raw/centralizado/piloto/
  folder_processed: data/staging/centralizado/
  folder_final: data/final/centralizado/
  folder_reports: reports/centralizado/
  modelo: models/centralizado/seleccionados/icy-sweep-102.joblib
  trh_model: 0.6747
  trh_riesgo_score: 350
  trh_distance_gower: 0.2679589
```

Los umbrales principales son:

| Parametro | Uso |
|---|---|
| `trh_model` | Umbral de probabilidad para convertir score del modelo en decision binaria. |
| `trh_riesgo_score` | Regla de negocio sobre el riesgo score. |
| `trh_distance_gower` | Corte usado para identificar clientes distantes o comparables en piloto. |

## Notebooks

### 1. `notebooks/1_data_understanding/data_understanding_buro_centralizado.ipynb`

Este notebook revisa los archivos raw de buro y mora para entender estructura, formatos, distribuciones y posibles problemas de calidad.

Trabaja principalmente con:

```text
Solapa Buro - Informes Generados de Manera Centralizada - Septiembre en Adelante.txt
Solapa - Mora Mayo-20 a Septiembre-21.txt
Solapa - Mora Mayo-20 a Septiembre-21 + Dias.txt
```

El notebook carga `params.yaml`, lee los archivos raw desde `folder_raw_aprobados`, convierte fechas, revisa variables, explora distribuciones y analiza la relacion entre la informacion de buro y la mora observada.

Su rol dentro del proyecto es exploratorio. Sirve para entender que variables existen, como vienen codificadas y que tan completa esta la informacion antes de construir la base de modelado.

Resultado esperado:

```text
Diagnostico exploratorio de los insumos raw.
Revision inicial de mora y variables de buro.
Insumos conceptuales para la etapa de preparacion.
```

Estado actual:

```text
No ejecutable con los archivos actuales, porque faltan los raw originales.
```

### 2. `notebooks/2_data_preparation/data_preparation_buro_centralizado.ipynb`

Este notebook construye la base procesada para modelado. Es la etapa donde los archivos raw se convierten en datasets Parquet reutilizables.

Consume informacion de:

```text
Buro centralizado
Datos personales
Mora historica
Transacciones Mastercard
Transacciones Visa
Rechazos Mastercard
Rechazos Visa
```

Las principales tareas son:

| Etapa | Descripcion |
|---|---|
| Lectura de datos | Carga archivos raw con diferentes separadores, codificaciones y estructuras. |
| Transacciones | Une y normaliza bases transaccionales de diferentes periodos y franquicias. |
| Rechazos | Consolida eventos de rechazo de transacciones. |
| Ajustes de formato | Convierte fechas, limpia montos, ajusta nombres de columnas y tipos de datos. |
| Processing buro | Depura variables de buro y organiza una base por cliente/fecha. |
| Funnel | Revisa perdidas de registros durante joins y filtros. |
| Eliminacion de nulos | Excluye variables con mas de 50% de nulidad. |
| Tipado de variables | Separa variables numericas, categoricas y ordinales para modelado posterior. |
| Variable objetivo | Calcula la maxima mora observada por cliente. |

Outputs principales:

```text
data/staging/centralizado/maxima_mora_alcanzada_buro_centralizado_with_recent_bureau.parquet
data/staging/centralizado/buro_centralizado_from_data_preparation_with_recent_bureau.parquet
```

En el repositorio actual existe el archivo de maxima mora y existe una variante enriquecida de la base de buro:

```text
data/staging/centralizado/buro_centralizado_from_data_preparation_with_external_variables.parquet
```

Estado actual:

```text
No ejecutable desde cero sin restaurar los raw.
La salida procesada necesaria para modelado si esta disponible parcialmente.
```

### 3. `notebooks/3_modeling/modeling_buro_centralizado.ipynb`

Este notebook realiza el modelado inicial. Es el primer punto del flujo que puede ejecutarse con los datos procesados disponibles.

Carga:

```text
data/staging/centralizado/buro_centralizado_from_data_preparation_with_external_variables.parquet
data/staging/centralizado/maxima_mora_alcanzada_buro_centralizado_with_recent_bureau.parquet
```

Construye la variable objetivo con una regla de mora:

```text
target = max_dias_mora >= 60
```

El notebook ordena los datos por fecha y separa conjuntos de entrenamiento, validacion y prueba respetando la temporalidad. Esto evita mezclar informacion futura dentro del entrenamiento.

Modelos evaluados:

| Modelo | Objetivo dentro del notebook |
|---|---|
| Regresion Logistica | Baseline interpretable y lineal. |
| Naive Bayes | Baseline probabilistico simple. |
| XGBoost | Modelo no lineal de mayor capacidad. |
| Random Forest | Comparacion adicional basada en ensambles de arboles. |

El preprocesamiento se construye con `ColumnTransformer` y `Pipeline` de scikit-learn. Se separan variables numericas, categoricas y ordinales; se aplican imputaciones, escalamiento y codificaciones segun corresponda.

Tambien se explora PCA como apoyo para entender estructura o reduccion de dimensionalidad, aunque el foco practico esta en los pipelines supervisados.

Resultado esperado:

```text
Comparacion inicial de modelos.
Metricas de desempeno en validacion.
Identificacion de candidatos para optimizacion.
```

Estado actual:

```text
Ejecutable con los Parquet incluidos.
Puede tardar porque entrena varios modelos.
```

### 4. `notebooks/4_optimization/RL_optimization_with_recent_bureau.ipynb`

Este notebook optimiza una Regresion Logistica usando la base procesada con variables externas.

Carga los mismos insumos de modelado:

```text
buro_centralizado_from_data_preparation_with_external_variables.parquet
maxima_mora_alcanzada_buro_centralizado_with_recent_bureau.parquet
```

El flujo interno es:

```text
Carga de datos
Definicion del target
Separacion temporal train/test
Separacion de variables por tipo
Construccion de pipeline
Barrido de hiperparametros
Validacion cruzada
Registro de experimentos en W&B
```

Usa `wandb` para registrar configuraciones, metricas y resultados. Tambien usa la metrica KS definida en `package/project/metrics/ks.py`.

Resultado esperado:

```text
Experimentos de Regresion Logistica optimizada.
Metricas comparables entre configuraciones.
Identificacion de mejores hiperparametros para RL.
```

Estado actual:

```text
Condicionalmente ejecutable.
Los datos existen, pero requiere W&B configurado si no se desactivan esas llamadas.
```

### 5. `notebooks/4_optimization/XGBoost_optimization_with_recent_bureau.ipynb`

Este notebook optimiza un modelo XGBoost para el mismo problema de mora.

Comparte estructura con el notebook de optimizacion de RL:

```text
Carga de Parquet procesados
Construccion del target
Separacion temporal
Definicion de variables
Pipeline de preprocesamiento
Barrido de hiperparametros
Validacion cruzada
Registro en W&B
```

El modelo central es:

```text
xgboost.XGBClassifier
```

El notebook busca configuraciones de XGBoost con mejor desempeno, usando metrica KS y metricas de clasificacion. Es una etapa orientada a encontrar candidatos fuertes para seleccion final.

Resultado esperado:

```text
Runs de optimizacion en W&B.
Modelos candidatos de XGBoost.
Metricas comparables por configuracion.
```

Estado actual:

```text
Condicionalmente ejecutable.
Los datos existen, pero depende de W&B y puede tardar por entrenamiento y validacion cruzada.
```

### 6. `notebooks/5_model_selection/model_selection_XGB_buro_centralizado.ipynb`

Este notebook toma los mejores modelos candidatos y realiza una seleccion mas fina sobre validacion y test.

Carga los Parquet procesados, reconstruye splits temporales y define nuevamente variables por tipo para preparar los pipelines.

La seleccion se apoya en:

```text
Metricas sin umbral
Metricas con diferentes umbrales
Matrices de confusion interactivas
Recall objetivo
Precision
Bad rate
KS
Analisis SHAP
```

El notebook incluye una etapa de consulta a W&B para identificar modelos candidatos. Luego reentrena o carga modelos preseleccionados y analiza umbrales de decision.

Una parte importante es la visualizacion de matrices de confusion para distintos thresholds. Para eso usa:

```text
package.project.viz.plot_functions.plot_confusion_matrix
```

Tambien genera predicciones de test y las guarda como Parquet:

```text
data/staging/centralizado/predicciones_centralizado_exalted-sweep-19.parquet
```

Finalmente, trabaja con SHAP para interpretar contribuciones de variables del modelo XGBoost.

Resultado esperado:

```text
Modelo seleccionado.
Umbral recomendado.
Predicciones de test.
Analisis de importancia/explicabilidad con SHAP.
Modelo exportado como .joblib.
```

Estado actual:

```text
Parcialmente ejecutable.
Los datos base existen, pero faltan modelos .joblib en models/pre-seleccionados/.
```

### 7. `notebooks/6_prediction/prediccion_base_rescate.ipynb`

Este notebook aplica el modelo sobre una base de clientes rechazados o de rescate.

Consume archivos raw de rechazados y genera una version procesada en Parquet para acelerar futuras ejecuciones:

```text
data/staging/centralizado/buro_centralizado_rescate.parquet
```

Luego carga un modelo preentrenado:

```text
models/pre-seleccionados/exalted-sweep-19.joblib
```

El flujo de prediccion es:

```text
Carga de datos de rescate
Normalizacion de columnas
Guardado/carga de Parquet intermedio
Ajuste de variables ordinales
Carga del pipeline entrenado
Prediccion de probabilidades
Aplicacion de umbral
Aplicacion de reglas de negocio
```

Las reglas de negocio combinan el score del modelo con criterios adicionales como `riesgo_score`.

Resultado esperado:

```text
Clientes de rescate scoreados.
Decision binaria segun umbral de modelo.
Filtro adicional por reglas de negocio.
```

Estado actual:

```text
No ejecutable con los archivos actuales.
Faltan raw de rechazados, Parquet intermedio y modelo .joblib.
```

### 8. `notebooks/6_prediction/prediccion_piloto.ipynb`

Este notebook aplica el modelo seleccionado sobre una base piloto.

Consume archivos Excel de piloto:

```text
Informes comerciales por ID - Calificacion centralizada Junio-30.xlsx
Datos Personales por ID - Calificacion centralizada Junio-30.xlsx
```

Luego genera y consume varios artefactos intermedios:

```text
data_to_geo_centralizado_piloto20220801.parquet
variables_buro_piloto_rules_350_20220801.parquet
train_buro_centralizado_whit_external_without_score_less_350.parquet
clientes_distantes_piloto_centralizado_20220801.parquet
KS_Train_piloto20220801.xlsx
```

El notebook tambien cruza datos de piloto con variables externas, aplica reglas asociadas a `riesgo_score`, calcula predicciones con el modelo configurado en `params.yaml` y evalua estabilidad mediante PSI/KS.

Una parte adicional es la seleccion de clientes por distancia de Gower, usada para comparar clientes piloto contra la poblacion de entrenamiento o identificar registros mas cercanos/distantes segun caracteristicas.

Resultado esperado:

```text
Base piloto scoreada.
Validaciones de estabilidad.
Seleccion o descarte por reglas de negocio.
Exportacion final de predicciones a Excel.
```

Output final esperado:

```text
data/final/centralizado/predicciones_piloto_20220801.xlsx
```

Estado actual:

```text
No ejecutable con los archivos actuales.
Faltan archivos raw de piloto, Parquet intermedios y modelo seleccionado.
```

## Paquete Python: `package/project`

El directorio `package/project` contiene funciones auxiliares reutilizadas por los notebooks. No es el nucleo del modelado completo; mas bien encapsula piezas repetidas para metricas, visualizaciones, estilos y geocodificacion.

### `package/project/metrics/ks.py`

Este modulo calcula metricas por deciles y la estadistica KS.

Funciones principales:

| Funcion | Proposito |
|---|---|
| `decile_metrics` | Divide predicciones en buckets por cuantiles y calcula eventos, no eventos, tasas acumuladas, KS, bad rate y bad rate acumulado. |
| `decile_metrics_test_from_train` | Aplica los cortes de deciles definidos en train sobre otro dataset, normalmente test o validacion. |
| `ks_score` | Funcion compatible con `make_scorer` de scikit-learn para evaluar KS dentro de pipelines y validacion cruzada. |

La logica de `decile_metrics` ordena los buckets de mayor a menor probabilidad predicha. Esto permite revisar la concentracion de eventos en los segmentos de mayor riesgo.

El KS se calcula como:

```text
KS = tasa acumulada de eventos - tasa acumulada de no eventos
```

El maximo KS sirve como indicador de separacion entre buenos y malos pagadores. En el contexto del proyecto, esta metrica se usa para comparar modelos y configuraciones, especialmente en optimizacion.

Detalle importante:

```text
ks_score usa variables globales para alternar entre train y test.
```

Esto permite que, durante validacion cruzada, el test use los cortes calculados con train. Es una solucion practica, aunque sensible al orden en que scikit-learn llama el scorer.

### `package/project/viz/plot_functions.py`

Este modulo contiene funciones de visualizacion usadas en analisis y seleccion de modelo.

Funciones principales:

| Funcion | Proposito |
|---|---|
| `plot_confusion_matrix` | Genera una matriz de confusion interactiva en Plotly con slider de thresholds. |
| `add_height_text` | Agrega etiquetas numericas encima de barras en graficos de Matplotlib. |

`plot_confusion_matrix` recibe una lista de matrices de confusion, un arreglo de thresholds y el indice del mejor umbral. Construye una tabla interactiva donde cada posicion del slider representa un threshold distinto.

Para cada threshold calcula:

```text
precision
recall
bad_rate
```

Esta visualizacion es util en `model_selection_XGB_buro_centralizado.ipynb`, donde la seleccion del umbral es tan importante como la seleccion del modelo.

`add_height_text` se usa para anotar graficos de barras con el valor de cada barra. Es una utilidad de presentacion para exploracion visual.

### `package/project/lib/__init__.py`

Este archivo configura imports comunes y estilos graficos.

Incluye:

```text
numpy
pandas
matplotlib
scipy.stats
seaborn
typing
os
```

Tambien define estilo visual:

```python
sns.set_style('whitegrid')
plt.style.use('seaborn-v0_8')
```

Su funcion es dejar un estilo consistente para notebooks que importen desde `package.project.lib`.

### `package/project/lib/geocode_functions.py`

Este modulo contiene funciones para geocodificar direcciones usando ArcGIS.

Funciones principales:

| Funcion | Proposito |
|---|---|
| `_load_local_secrets` | Carga credenciales desde `.env.local` o `.env` sin depender de librerias adicionales. |
| `_get_arcgis_client` | Inicializa cliente ArcGIS usando `ARCGIS_USERNAME` y `ARCGIS_PASSWORD`. |
| `get_coordinates` | Geocodifica una direccion y devuelve latitud, longitud y score. |
| `get_geocode` | Toma un DataFrame con componentes de direccion, arma strings de direccion y geocodifica fila por fila. |

El resultado de `get_coordinates` es una serie con:

```text
lat
lon
score
```

Si ArcGIS no encuentra resultado, devuelve `NaN` en esos campos. Si ocurre otro error, imprime el error y lo retorna.

`get_geocode` concatena columnas de direccion, limpia valores `nan`, corrige un patron especifico de texto y aplica `get_coordinates` con barra de progreso de `tqdm`.

Las credenciales ya no estan embebidas en el codigo. Se esperan como variables de entorno:

```text
ARCGIS_USERNAME
ARCGIS_PASSWORD
```

O en un archivo local no versionado:

```text
.env.local
```

### `package/project/__init__.py`, `metrics/__init__.py`, `viz/__init__.py`

Estos archivos marcan los directorios como paquetes Python importables. No contienen logica propia.

### `package/bna`

Este directorio funciona como compatibilidad hacia atras para notebooks antiguos que todavia importan:

```python
package.bna.metrics.ks
```

Internamente redirige hacia:

```python
package.project.metrics.ks
```

Su objetivo es evitar que notebooks heredados fallen por cambios en el nombre del paquete.

## Metricas y Criterios de Evaluacion

El proyecto no evalua los modelos solamente por accuracy. Dado que la mora es un evento desbalanceado, el flujo se apoya en metricas mas utiles para riesgo:

| Metrica | Uso |
|---|---|
| KS | Mide separacion entre eventos y no eventos. |
| Recall | Controla que proporcion de malos se captura. |
| Precision | Mide pureza de los clientes marcados como riesgo. |
| Bad rate | Evalua incidencia de mora dentro de grupos o decisiones. |
| Matriz de confusion | Permite revisar falsos positivos y falsos negativos por threshold. |

La seleccion de threshold es parte central del flujo. El modelo produce probabilidades, pero la decision operativa depende de un corte. Por eso el proyecto analiza matrices de confusion a multiples thresholds.

## Resultados Esperados del Proyecto

Cuando todos los insumos estan disponibles, el flujo completo produce:

```text
Base procesada de buro centralizado
Variable objetivo de maxima mora
Modelos entrenados y optimizados
Metricas por validacion/test
Modelo seleccionado en formato .joblib
Predicciones de test
Predicciones para piloto o rescate
Reportes visuales e interpretabilidad SHAP
```

Los outputs mas importantes son:

```text
data/staging/centralizado/*.parquet
models/**/*.joblib
data/final/centralizado/*.xlsx
reports/centralizado/
```

## Estado Actual del Repositorio

El repositorio actual permite entender el flujo y ejecutar la etapa de modelado con datos procesados. No permite reproducir todo desde raw porque faltan archivos fuente originales y modelos entrenados.

Estado por etapa:

| Etapa | Estado actual |
|---|---|
| Entendimiento de datos | Requiere raw. |
| Preparacion de datos | Requiere raw. |
| Modelado inicial | Ejecutable con Parquet incluidos. |
| Optimizacion | Ejecutable con condiciones; requiere W&B o desactivar logging. |
| Seleccion final | Parcial; faltan modelos preseleccionados. |
| Prediccion rescate | Requiere raw y modelo. |
| Prediccion piloto | Requiere raw, modelo y Parquet intermedios. |

## Observaciones Tecnicas

Hay diferencias entre algunos nombres historicos y nombres actuales del paquete. Por eso existe una capa de compatibilidad `package/bna`.

Los notebooks fueron desarrollados como flujo analitico, no como pipeline automatizado. Varias rutas, nombres de archivos y artefactos estan escritos directamente en celdas. `params.yaml` ayuda a centralizar rutas base, pero no todos los artefactos estan completamente parametrizados.

El proyecto depende de archivos externos sensibles o pesados que no forman parte del repositorio limpio. Esta separacion es esperada para datos raw, modelos entrenados y credenciales.

La parte de geocodificacion requiere ArcGIS y credenciales locales. Esa funcionalidad esta encapsulada en `package/project/lib/geocode_functions.py`, pero no es necesaria para ejecutar el notebook principal de modelado si ya se cuenta con la base procesada.

## Lectura Recomendada del Proyecto

Para entender el proyecto sin ejecutar todo:

```text
1. Revisar params.yaml para rutas y umbrales.
2. Revisar notebooks/2_data_preparation para entender como se construye la base.
3. Revisar notebooks/3_modeling para entender target, variables y modelos.
4. Revisar notebooks/5_model_selection para entender seleccion de umbral/modelo.
5. Revisar package/project/metrics/ks.py para entender la metrica KS usada.
6. Revisar package/project/viz/plot_functions.py para entender visualizaciones de thresholds.
```

Para ejecutar algo con los archivos disponibles, el punto mas estable es:

```text
notebooks/3_modeling/modeling_buro_centralizado.ipynb
```
