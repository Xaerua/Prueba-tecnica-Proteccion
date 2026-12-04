"""Configuración del pipeline leída desde variables de entorno.

Concentra en un solo lugar los valores que el código original tenía escritos
a mano (proyecto, dataset, bucket, host), para que el mismo contenedor sirva
en cualquier ambiente cambiando solo el archivo ``env-docker``.
"""

import os
from dataclasses import dataclass
from typing import Mapping, Optional


class ConfigError(ValueError):
    """Falta una variable de entorno obligatoria."""


def _required(env: Mapping[str, str], name: str) -> str:
    """Devuelve el valor de ``name`` o falla con un mensaje claro."""
    value = env.get(name, "").strip()
    if not value:
        raise ConfigError(f"Falta la variable de entorno obligatoria {name}")
    return value


@dataclass(frozen=True)
class Settings:  # pylint: disable=too-many-instance-attributes
    """Parámetros de origen (SQL Server), secretos y destino (BigQuery)."""

    secrets_project: str
    bigquery_project: str
    sqlserver_host: str
    sqlserver_database: str
    source_table: str
    bigquery_dataset: str
    gcs_temp_bucket: str
    sqlserver_port: int = 1433
    sqlserver_fetchsize: int = 10_000
    user_secret_id: str = "usuario_oracle"
    password_secret_id: str = "contrasena_oracle"

    @classmethod
    def from_env(cls, env: Optional[Mapping[str, str]] = None) -> "Settings":
        """Construye la configuración a partir de ``env`` (por defecto, ``os.environ``)."""
        env = os.environ if env is None else env
        return cls(
            secrets_project=_required(env, "PROJECT"),
            bigquery_project=_required(env, "GCP_PROJECT"),
            sqlserver_host=_required(env, "SQLSERVER_HOST"),
            sqlserver_database=_required(env, "SQLSERVER_DATABASE"),
            source_table=_required(env, "SOURCE_TABLE"),
            bigquery_dataset=_required(env, "BQ_DATASET"),
            gcs_temp_bucket=_required(env, "GCS_TEMP_BUCKET"),
            sqlserver_port=int(env.get("SQLSERVER_PORT", "1433")),
            sqlserver_fetchsize=int(env.get("SQLSERVER_FETCHSIZE", "10000")),
            user_secret_id=env.get("SQLSERVER_USER_SECRET", "usuario_oracle"),
            password_secret_id=env.get("SQLSERVER_PASSWORD_SECRET", "contrasena_oracle"),
        )
