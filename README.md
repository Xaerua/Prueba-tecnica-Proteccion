# Prueba técnica: depuración y refactorización de un pipeline PySpark

El pipeline lee transacciones financieras de SQL Server, las limpia, calcula el gasto total por cliente y el top de clientes, y guarda cada resultado en BigQuery. El código original no se podía ejecutar ni construir en Docker. Esta versión corrige cada error, separa el código por responsabilidades, cubre todo con pruebas unitarias y obtiene 10/10 en pylint.

El detalle de cada error (archivo, línea, tipo y corrección) está en [docs/inventario-errores.md](docs/inventario-errores.md). La historia de commits muestra el paso del código original (primer commit) a la versión final.

## Estructura

```
src/
  main.py                  Orquestación: secretos -> lectura -> análisis -> escritura
  config.py                Configuración desde variables de entorno
  secret_manager.py        Lectura de secretos de Google Secret Manager
  readers.py               Lectura de SQL Server (JDBC) o CSV local
  transaction_analyzer.py  Limpieza y agregaciones
  bigquery_writer.py       Escritura en BigQuery
tests/                     Pruebas unitarias (Spark local y servicios simulados)
docs/inventario-errores.md Errores encontrados y su corrección
```

## Respuestas a las tareas

**1. Errores de sintaxis y ejecución.** El más visible es la coma que falta en el diccionario de opciones JDBC, que impide interpretar `main.py`. Le siguen la variable inexistente `datos_ejecutar`, el módulo `utils.bigquery` que no existe, el método `report_top_clients` sin `self`, la escritura de una lista en BigQuery (resultado de `collect()`) y un `requirements.txt` que no se puede instalar en Python 3.12. La lista completa está en el inventario.

**2. Lógica redundante o ineficiente.** Se crean tres clientes de Secret Manager, la consulta se define dos veces y trae todas las columnas, y la misma agregación por cliente se calcula dos veces. Lo más costoso es que el DataFrame limpio se usaba en tres acciones sin caché: Spark es perezoso, así que cada escritura volvía a leer SQL Server completo. Ahora se lee una vez, solo con las columnas necesarias, y la versión limpia queda en caché.

**3. Refactorización.** Cada responsabilidad tiene su módulo: configuración, secretos, lectura, análisis y escritura. `TransactionAnalyzer` ya no lee archivos ni imprime; recibe un DataFrame y devuelve DataFrames. `main.py` solo orquesta y no ejecuta nada al importarse, lo que permite probarlo. Los valores fijos (proyecto, dataset, bucket, host) pasaron a `env-docker`.

**4. Por qué `drop_duplicates()` no funcionaba.** Los DataFrames de Spark son inmutables: ninguna transformación modifica el DataFrame sobre el que se llama, sino que devuelve uno nuevo que describe el resultado. El código original hacía `dataframe.drop_duplicates()` sin asignar el retorno, así que el DataFrame nuevo, sin duplicados, se descartaba y la función devolvía el original con todos sus duplicados. Además, las transformaciones son perezosas, y esa línea ni siquiera llegaba a ejecutarse. La corrección es encadenar el resultado: `dataframe = dataframe.dropDuplicates()`. Hay un segundo detalle: el original hacía `dropna()` antes de convertir tipos, así que un monto no numérico pasaba la limpieza. Ahora se convierte primero y luego se descartan los nulos, solo en las columnas que el análisis usa.

**5. Análisis múltiples sin modificar el DataFrame original.** `TransactionAnalyzer` guarda el DataFrame de origen y nunca lo reasigna. La limpieza se calcula una vez y se reutiliza en cada análisis; cada método devuelve un DataFrame nuevo. Así se pueden encadenar o repetir análisis sobre la misma fuente, y la prueba `test_clean_data_does_not_modify_original` lo verifica.

**6. Comentarios.** Cada módulo abre con una descripción de su propósito, cada función tiene docstring y las secciones del analizador y del Dockerfile están separadas con comentarios.

## Supuestos

- **Tabla de origen.** La consulta original lee `LcsLog.dbo.ConferenceMessages`, cuyo nombre no corresponde a transacciones, pero el análisis exige las columnas `client_id`, `amount` y `quantity`. La tabla quedó configurable (`SOURCE_TABLE`) y se asume que tiene esas columnas.
- **Gasto de un cliente.** El original medía el total con `amount * quantity` y el top de clientes solo con `amount`. Se unificó en `amount * quantity`, que es el gasto real cuando una transacción tiene varias unidades.
- **Dos proyectos de GCP.** `PROJECT` (pro-ambiente-pruebas) se usa para Secret Manager y `GCP_PROJECT` (pro-ambiente) para BigQuery, que es como el original los usaba.
- **Secretos.** Se conservan los nombres originales (`usuario_oracle`, `contrasena_oracle`) aunque la base sea SQL Server, para no romper los secretos existentes; se pueden cambiar con `SQLSERVER_USER_SECRET` y `SQLSERVER_PASSWORD_SECRET`.
- **Archivos sin cambios.** `pytest.ini` no necesitó corrección; bastó crear la carpeta `tests/` que ya declaraba.

## Variables de entorno

| Variable | Obligatoria | Uso |
|---|---|---|
| `PROJECT` | Sí | Proyecto de GCP de Secret Manager |
| `GCP_PROJECT` | Sí | Proyecto de GCP de BigQuery |
| `SQLSERVER_HOST` | Sí | Host de SQL Server |
| `SQLSERVER_DATABASE` | Sí | Base de datos de origen |
| `SOURCE_TABLE` | Sí | Tabla de transacciones |
| `BQ_DATASET` | Sí | Dataset de destino |
| `GCS_TEMP_BUCKET` | Sí | Bucket temporal del conector de BigQuery |
| `SQLSERVER_PORT` | No | Por defecto 1433 |
| `SQLSERVER_FETCHSIZE` | No | Por defecto 10 000 |
| `SQLSERVER_USER_SECRET` | No | Por defecto `usuario_oracle` |
| `SQLSERVER_PASSWORD_SECRET` | No | Por defecto `contrasena_oracle` |

## Verificación

Resultados en Linux (Ubuntu, x86_64) con Python 3.12.3, Java 17 (Temurin 17.0.21) y las versiones fijadas en `requirements-dev.txt`:

| Prueba | Exigido | Resultado |
|---|---|---|
| `pylint src tests` | ≥ 8,0 | 10,00/10 |
| `pytest` | todas pasan | 22 de 22 |
| Cobertura | ≥ 60 % | 98 % |

Las dos líneas sin cubrir de `main.py` son la creación real de la sesión de Spark y la llamada a `main()` bajo `if __name__ == "__main__":`, que en las pruebas se sustituyen por dobles. La construcción de la imagen (`docker build`) no se pudo verificar en el equipo de desarrollo porque no tiene Docker; el Dockerfile usa las mismas versiones de Java y PySpark con que se ejecutaron las pruebas. Los conectores de SQL Server y BigQuery tampoco se ejercitan en las pruebas, porque requieren los servicios reales.

## Cómo ejecutar

Requisitos locales: Python 3.12 y Java 17 (PySpark necesita la JVM).

```bash
make install       # dependencias de ejecución y desarrollo
make unit_test     # pytest con cobertura mínima del 60 %
make static_test   # pylint sobre src y tests, mínimo 8
make docker_build  # imagen con Java, PySpark y los conectores
make docker_run    # monta las credenciales de gcloud y ejecuta el pipeline
```
