# Inventario de errores del código original

Este inventario recoge cada error encontrado en la línea base (commit `aa69e7d`), con su tipo y la corrección aplicada. Los números de línea se refieren al código original.

Tipos: **S** sintaxis · **E** ejecución · **L** lógica · **R** redundancia o ineficiencia · **P** estilo PEP8 · **Seg** seguridad · **I** infraestructura.

## src/main.py

| Línea | Tipo | Error | Corrección |
|---|---|---|---|
| 36 | S | Falta la coma después de `"password": contraseña`; el archivo no se puede interpretar. | Opciones JDBC generadas por `build_jdbc_options()`. |
| 54 | E | `return datos_ejecutar` devuelve una variable inexistente; la lectura quedó en `df_muestras`. | `read_sql_server()` devuelve el DataFrame leído. |
| 13 | E | `from utils.bigquery import BigqueryManager`: el módulo `utils` no existe en el repositorio. | Import eliminado; la escritura vive en `bigquery_writer.py`. |
| 9, 10, 12 | E | `office365` y `paramiko` no están en `requirements.txt` ni se usan. | Imports eliminados. |
| 15 | E | `pyspark` se importa pero no está en `requirements.txt`. | Añadido a `requirements.txt`. |
| 22–28 | L | `usuario` y `contraseña` son objetos `SecretManagerServiceClient`, no el valor del secreto. Se crean tres clientes, `response` se sobrescribe y nunca se lee `payload.data.decode()`. | `get_secret()` con un solo cliente que devuelve el texto del secreto. |
| 32 | E | La URL JDBC no es f-string: `{host}`, `{port}` y `{database}` quedan literales. | URL construida con los valores de configuración. |
| 19, 32 | E | `host` está vacío; `port` y `database` no existen. | Variables de entorno `SQLSERVER_HOST`, `SQLSERVER_PORT` y `SQLSERVER_DATABASE`. |
| 33 | L | Driver de Oracle (`oracle.jdbc.driver.OracleDriver`) con URL de SQL Server. | `com.microsoft.sqlserver.jdbc.SQLServerDriver`. |
| 38 | E | `block_size` no es una opción JDBC de Spark. | Eliminada. |
| 37 | R | `fetchsize` de 500 000 filas por viaje presiona la memoria del driver. | 10 000, configurable con `SQLSERVER_FETCHSIZE`. |
| 30, 51 | R | La consulta se define dos veces y hace `SELECT *`. | Una sola consulta que trae solo las columnas que el análisis usa. |
| 30 | L | Se lee `LcsLog.dbo.ConferenceMessages`, cuyo nombre no corresponde a transacciones; el análisis exige `client_id`, `amount` y `quantity`. | Tabla configurable con `SOURCE_TABLE`; ver supuestos en el README. |
| 43 | E | `spark.jars` apunta a un directorio; Spark espera una lista de archivos `.jar`. | Los JAR se instalan en el classpath de PySpark desde el Dockerfile. |
| 44–49 | R | 12 GB de memoria y 4 núcleos en un contenedor local; `shuffle.partitions=200` es el valor por defecto. `appName` dice «TestPostG». | Sesión mínima con nombre descriptivo. |
| 52 | Seg | `print(f"options : {options}")` imprimiría usuario y contraseña en el log. | Eliminado. |
| 16–18 | Seg | Comentario con la IP interna del servidor dentro del código. | El host pasa a `env-docker`. |
| 57 | E | `temporaryGcsBucket` espera el nombre de un bucket, no una ruta `gs://…/salida24`. | Nombre del bucket en `GCS_TEMP_BUCKET`. |
| 58, 62 | R | Proyecto y dataset de BigQuery escritos a mano. | Variables `GCP_PROJECT` y `BQ_DATASET`. |
| 60 | L | `option("header", False)` no aplica a BigQuery. | Eliminada. |
| 69 | E | `TransactionAnalyzer(datos)` recibe un DataFrame; el constructor esperaba una `SparkSession`. | El analizador recibe el DataFrame de transacciones. |
| 73, 78, 82 | L | `print(df.show(5))` imprime `None`, porque `show()` ya imprime y devuelve `None`. | `show()` directo. |
| 76 | E | `guardar(total_amount, …)` recibe una lista (resultado de `collect()`) y falla en `.write`. | El método devuelve un DataFrame. |
| 1–8, 11 | R | Diez imports sin usar (`datetime`, `json`, `socket`, `sys`, `urlparse`, `NotFound`, `storage`, `pandas`…). | Eliminados. |
| 20–28, 68–82 | E | Todo se ejecuta al importar el módulo (incluidas las llamadas a Secret Manager), así que no se puede probar. | Función `main()` protegida por `if __name__ == "__main__":`. |
| 21 | R | `NOMBRE_OBJETO` se lee y no se usa. | Eliminado. |
| 26 | P | Identificador no ASCII (`contraseña`). | Nombres ASCII. |

## src/TransactionAnalyzer.py

| Línea | Tipo | Error | Corrección |
|---|---|---|---|
| 22 | E | `report_top_clients` no declara `self`; cualquier llamada lanza `TypeError`. | Método de instancia correcto. |
| 14 | L | `dataframe.drop_duplicates()` descarta su resultado: los DataFrames son inmutables (ver README, tarea 4). | Se asigna el DataFrame que devuelve `dropDuplicates()`. |
| 19 | R | `collect()` trae todos los datos al driver y devuelve una lista. | Se devuelve el DataFrame agregado. |
| 19 | E | La columna resultante se llama `sum(total)`, nombre que BigQuery rechaza. | Alias `total_amount`. |
| 18, 23 | L | El total usa `amount * quantity` y el top de clientes solo `amount`: dos métricas distintas para «lo que gasta un cliente». | Una sola métrica, `amount * quantity`. |
| 17–26 | R | La misma agregación por `client_id` se calcula dos veces. | El top reutiliza la agregación del total. |
| 25 | L | `show()` dentro del método mezcla cálculo con presentación. | La presentación queda en `main.py`. |
| 13 | L | `dropna()` sin columnas descarta filas por nulos en columnas que el análisis no usa. | `dropna(subset=…)` sobre las columnas requeridas. |
| 9 | L | La lectura CSV sin esquema deja `amount` y `quantity` como texto. | Conversión explícita de tipos en la limpieza. |
| 28–36 | E | Código ejecutable al nivel del módulo: al importarlo desde `main.py` crea una sesión y busca `transactions.csv`. | Eliminado; la lectura CSV queda en `readers.py`. |
| 8–10 | R | La clase mezcla lectura de archivos con análisis. | Lectura separada en `readers.py`. |
| — | P | Nombre de módulo en CamelCase y finales de línea CRLF. | `transaction_analyzer.py`, finales LF. |

## Infraestructura

| Archivo | Tipo | Error | Corrección |
|---|---|---|---|
| requirements.txt | I | 142 dependencias, casi todas ajenas al proyecto (tensorflow, keras, mlflow, jax, flask…). Versiones como `numpy==1.23.5` y `tensorflow==2.12.0` no tienen soporte para Python 3.12, así que `docker build` falla. | Solo `pyspark` y `google-cloud-secret-manager`; herramientas de desarrollo en `requirements-dev.txt`. |
| Dockerfile | I | No instala Java (PySpark lo necesita) ni el driver JDBC de SQL Server ni el conector de BigQuery. | Java 17, los dos JAR y usuario sin privilegios. |
| Dockerfile | R | `WORKDIR` repetido y dos capas `RUN pip`. | Una sola instrucción por paso. |
| Makefile | I | El nombre de la imagen cambia entre `build`, `push` y `run` (proyecto y repositorio distintos). | Variable `IMAGE` única. |
| Makefile | I | `static_test` solo revisa `main.py` y su comentario exige 6 cuando la prueba exige 8. | `pylint src tests --fail-under=8`. |
| Makefile | Seg | Ruta personal de otro usuario fija en `docker_run`. | Variable `CREDENTIALS` con la ruta estándar de gcloud. |
| Makefile | R | `GOOGLE_APPLICATION_CREDENTIALS` repetida en `docker_run` y en `env-docker`. | Queda solo en `env-docker`. |
| pytest.ini | I | `testpaths=tests` apunta a una carpeta inexistente. | Carpeta `tests/` creada; el archivo no necesitó cambios. |
