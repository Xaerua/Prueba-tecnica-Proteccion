"""Fixtures compartidas: una SparkSession local para toda la corrida."""

import pytest
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark():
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
