"""Lectura de secretos desde Google Secret Manager.

El código original guardaba el *cliente* de Secret Manager en las variables de
usuario y contraseña. Aquí se devuelve el texto del secreto.
"""

from google.cloud import secretmanager


def get_secret(project_id: str, secret_id: str, client=None) -> str:
    """Devuelve la última versión del secreto ``secret_id`` como texto.

    ``client`` permite reutilizar un único cliente para varios secretos y
    sustituirlo por un doble en las pruebas.
    """
    client = client or secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("utf-8")
