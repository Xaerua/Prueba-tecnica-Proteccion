"""Pipeline: lee transacciones de SQL Server, las analiza y guarda en BigQuery.

Flujo: configuración -> secretos -> lectura JDBC -> limpieza -> agregaciones
-> escritura de cada resultado en su tabla de BigQuery.
"""

from typing import Callable, Dict

from google.cloud import secretmanager
from pyspark.sql import DataFrame, SparkSession

from bigquery_writer import write_table
from config import Settings
from readers import build_jdbc_options, read_sql_server
from secret_manager import get_secret
from transaction_analyzer import TransactionAnalyzer

TOP_CLIENTS = 5
PREVIEW_ROWS = 5

Writer = Callable[[DataFrame, str, Settings], None]


def build_spark_session(app_name: str = "transaction-analyzer") -> SparkSession:
    """Crea (o reutiliza) la sesión de Spark del pipeline."""
    return SparkSession.builder.appName(app_name).getOrCreate()


def run_analysis(transactions: DataFrame) -> Dict[str, DataFrame]:
    """Ejecuta los análisis y devuelve cada resultado con su tabla de destino."""
    analyzer = TransactionAnalyzer(transactions)
    return {
        "datos_limpios": analyzer.clean_data(),
        "total_amount": analyzer.calculate_total_amount(),
        "top_clients": analyzer.report_top_clients(TOP_CLIENTS),
    }


def save_results(
    results: Dict[str, DataFrame], settings: Settings, writer: Writer = write_table
) -> None:
    """Guarda cada resultado en BigQuery y muestra una vista previa."""
    for table, dataframe in results.items():
        writer(dataframe, table, settings)
        print(f"------------------- {table} -------------------")
        dataframe.show(PREVIEW_ROWS)


def main() -> None:
    """Punto de entrada del contenedor."""
    settings = Settings.from_env()

    # Un solo cliente de Secret Manager para los dos secretos.
    client = secretmanager.SecretManagerServiceClient()
    user = get_secret(settings.secrets_project, settings.user_secret_id, client)
    password = get_secret(settings.secrets_project, settings.password_secret_id, client)

    spark = build_spark_session()
    try:
        transactions = read_sql_server(spark, build_jdbc_options(settings, user, password))
        save_results(run_analysis(transactions), settings)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
