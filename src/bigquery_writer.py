"""Escritura de DataFrames en BigQuery con el conector de Spark."""

from pyspark.sql import DataFrame

from config import Settings


def table_id(settings: Settings, table: str) -> str:
    """Identificador completo ``proyecto.dataset.tabla``."""
    return f"{settings.bigquery_project}.{settings.bigquery_dataset}.{table}"


def write_table(dataframe: DataFrame, table: str, settings: Settings) -> None:
    """Sobrescribe ``table`` en BigQuery con el contenido de ``dataframe``.

    El conector escribe primero en ``gcs_temp_bucket`` (escritura indirecta);
    la opción espera el nombre del bucket, no una ruta ``gs://``.
    """
    (
        dataframe.write.format("bigquery")
        .mode("overwrite")
        .option("table", table_id(settings, table))
        .option("temporaryGcsBucket", settings.gcs_temp_bucket)
        .save()
    )
