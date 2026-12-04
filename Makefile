# Imagen única para build, push y run. Se puede sobrescribir al invocar:
#   make docker_build IMAGE=otro/registro:tag
IMAGE ?= us-east1-docker.pkg.dev/pro-ambiente-pruebas/docker-pipelines/transaction-analyzer:latest

# Credenciales por defecto de gcloud (application-default login) del usuario actual.
CREDENTIALS ?= $(HOME)/.config/gcloud/application_default_credentials.json

.PHONY: install unit_test static_test docker_build docker_push docker_run

# Instala las dependencias de ejecución y de desarrollo en el entorno activo.
install:
	pip install -r requirements-dev.txt

# Pruebas unitarias. La cobertura debe ser superior al 60 %.
unit_test:
	pytest --cov-config=pytest.ini --cov=src --cov-report=term-missing --cov-fail-under=60

# Pruebas estáticas sobre todo el código. Puntaje mínimo de 8.
static_test:
	pylint src tests --fail-under=8

docker_build:
	docker build --no-cache -t $(IMAGE) .

docker_push:
	docker push $(IMAGE)

# Monta las credenciales de GCP en la ruta que declara env-docker.
docker_run:
	docker run --env-file env-docker \
		-v $(CREDENTIALS):/tmp/keys/gcp.json:ro \
		$(IMAGE)
