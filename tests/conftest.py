"""Fixtures compartidas: SparkSession local, transacciones y configuración."""

import pytest
from pyspark.sql import SparkSession

from config import Settings


@pytest.fixture(name="spark", scope="session")
def fixture_spark():
    """Sesión local mínima: un hilo, pocas particiones y sin interfaz web."""
    session = (
        SparkSession.builder.master("local[1]")
        .appName("tests")
        .config("spark.sql.shuffle.partitions", "1")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()


@pytest.fixture
def transactions(spark):
    """Transacciones con un duplicado exacto, un nulo y un monto inválido."""
    rows = [
        ("c1", "10.0", "2", "nota"),
        ("c1", "10.0", "2", "nota"),  # duplicado exacto
        ("c2", "5.0", "1", None),  # nulo en columna no usada: se conserva
        ("c3", "100.0", "1", "x"),
        ("c4", None, "3", "x"),  # sin monto: se descarta
        ("c5", "abc", "1", "x"),  # monto no numérico: se descarta
    ]
    return spark.createDataFrame(rows, ["client_id", "amount", "quantity", "note"])


@pytest.fixture(name="settings")
def fixture_settings():
    """Configuración completa con valores de prueba."""
    return Settings(
        secrets_project="proyecto-secretos",
        bigquery_project="proyecto-bq",
        sqlserver_host="10.0.0.1",
        sqlserver_database="LcsLog",
        source_table="dbo.Transacciones",
        bigquery_dataset="sx_datos",
        gcs_temp_bucket="bucket-temporal",
    )
