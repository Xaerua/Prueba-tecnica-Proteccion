"""Pruebas de la lectura de configuración desde variables de entorno."""

import pytest

from config import ConfigError, Settings

BASE_ENV = {
    "PROJECT": "proyecto-secretos",
    "GCP_PROJECT": "proyecto-bq",
    "SQLSERVER_HOST": "10.0.0.1",
    "SQLSERVER_DATABASE": "LcsLog",
    "SOURCE_TABLE": "dbo.Transacciones",
    "BQ_DATASET": "sx_datos",
    "GCS_TEMP_BUCKET": "bucket-temporal",
}


def test_from_env_applies_defaults():
    settings = Settings.from_env(BASE_ENV)

    assert settings.sqlserver_port == 1433
    assert settings.sqlserver_fetchsize == 10_000
    assert settings.user_secret_id == "usuario_oracle"


def test_from_env_reads_optional_overrides():
    env = {**BASE_ENV, "SQLSERVER_PORT": "1500", "SQLSERVER_USER_SECRET": "usr"}

    settings = Settings.from_env(env)

    assert settings.sqlserver_port == 1500
    assert settings.user_secret_id == "usr"


@pytest.mark.parametrize("missing", ["PROJECT", "SQLSERVER_HOST", "GCS_TEMP_BUCKET"])
def test_from_env_fails_without_required_variable(missing):
    env = {**BASE_ENV, missing: "  "}

    with pytest.raises(ConfigError, match=missing):
        Settings.from_env(env)
