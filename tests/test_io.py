"""Pruebas de lectura, escritura y secretos (servicios externos simulados)."""

from unittest.mock import MagicMock

from bigquery_writer import table_id, write_table
from config import Settings
from readers import (
    SQLSERVER_DRIVER,
    build_jdbc_options,
    build_source_query,
    read_csv,
    read_sql_server,
)
from secret_manager import get_secret

SETTINGS = Settings(
    secrets_project="proyecto-secretos",
    bigquery_project="proyecto-bq",
    sqlserver_host="10.0.0.1",
    sqlserver_database="LcsLog",
    source_table="dbo.Transacciones",
    bigquery_dataset="sx_datos",
    gcs_temp_bucket="bucket-temporal",
)


def test_build_source_query_selects_only_required_columns():
    assert build_source_query("dbo.T") == "SELECT client_id, amount, quantity FROM dbo.T"


def test_build_jdbc_options_targets_sql_server():
    options = build_jdbc_options(SETTINGS, "usuario", "clave")

    assert options["url"].startswith("jdbc:sqlserver://10.0.0.1:1433;databaseName=LcsLog")
    assert options["driver"] == SQLSERVER_DRIVER
    assert options["user"] == "usuario"
    assert options["fetchsize"] == "10000"


def test_read_sql_server_uses_jdbc_format():
    spark = MagicMock()

    read_sql_server(spark, {"url": "jdbc:x"})

    spark.read.format.assert_called_once_with("jdbc")
    spark.read.format.return_value.options.assert_called_once_with(url="jdbc:x")


def test_read_csv_reads_header(spark, tmp_path):
    path = tmp_path / "transactions.csv"
    path.write_text("client_id,amount,quantity\nc1,10,2\n", encoding="utf-8")

    dataframe = read_csv(spark, str(path))

    assert dataframe.columns == ["client_id", "amount", "quantity"]
    assert dataframe.count() == 1


def test_write_table_uses_full_table_id_and_bucket():
    dataframe = MagicMock()
    writer = dataframe.write.format.return_value.mode.return_value

    write_table(dataframe, "total_amount", SETTINGS)

    dataframe.write.format.assert_called_once_with("bigquery")
    writer.option.assert_called_once_with("table", table_id(SETTINGS, "total_amount"))
    writer.option.return_value.option.assert_called_once_with(
        "temporaryGcsBucket", "bucket-temporal"
    )
    writer.option.return_value.option.return_value.save.assert_called_once()


def test_table_id_joins_project_dataset_and_table():
    assert table_id(SETTINGS, "top_clients") == "proyecto-bq.sx_datos.top_clients"


def test_get_secret_returns_decoded_payload():
    client = MagicMock()
    client.access_secret_version.return_value.payload.data = b"valor"

    assert get_secret("p", "s", client) == "valor"
    client.access_secret_version.assert_called_once_with(
        request={"name": "projects/p/secrets/s/versions/latest"}
    )
