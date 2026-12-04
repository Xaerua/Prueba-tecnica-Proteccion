"""Lectura de transacciones: SQL Server por JDBC o un CSV local.

La lectura se separó de ``TransactionAnalyzer`` para que la clase solo analice
y pueda probarse con cualquier DataFrame.
"""

from pyspark.sql import DataFrame, SparkSession

from config import Settings
from transaction_analyzer import REQUIRED_COLUMNS

SQLSERVER_DRIVER = "com.microsoft.sqlserver.jdbc.SQLServerDriver"


def build_source_query(table: str) -> str:
    """Consulta que trae solo las columnas que el análisis usa (no ``SELECT *``)."""
    return f"SELECT {', '.join(REQUIRED_COLUMNS)} FROM {table}"


def build_jdbc_options(settings: Settings, user: str, password: str) -> dict:
    """Opciones JDBC de Spark para SQL Server."""
    return {
        "url": (
            f"jdbc:sqlserver://{settings.sqlserver_host}:{settings.sqlserver_port};"
            f"databaseName={settings.sqlserver_database};encrypt=true"
        ),
        "driver": SQLSERVER_DRIVER,
        "query": build_source_query(settings.source_table),
        "user": user,
        "password": password,
        "fetchsize": str(settings.sqlserver_fetchsize),
    }


def read_sql_server(spark: SparkSession, options: dict) -> DataFrame:
    """Lee la consulta de SQL Server descrita en ``options``."""
    return spark.read.format("jdbc").options(**options).load()


def read_csv(spark: SparkSession, path: str) -> DataFrame:
    """Lee un CSV con encabezado; útil para ejecutar el análisis en local."""
    return spark.read.option("header", True).csv(path)
