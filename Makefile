# Este comando construye el paquete instalando también los
# módulos para pruebas. Debe correrse cada que se realizan modificaciones
# a los modulos una vez se ha compilado el paquete la primera vez

# Comando para realizar pruebas unitarias. La covertura debe ser superior
# al 60%
unit_test:
	pytest --cov-config=pytest.ini --cov=src

# Comando de pruebas estáticas. debe pasarse con un puntaje mínimo de 6
static_test:
	pylint src/main.py 

docker_build_pruebas:
	docker build --no-cache -t us-east1-docker.pkg.dev/pro-ambiente/docker-pipelines/docker_imagen_escritura_sharepoint .

docker_push_pruebas:
	docker push us-east1-docker.pkg.dev/pro-ambiente-pruebas/docker-pipelines/docker_imagen_escritura_sharepoint:latest

docker_run:
	docker run --env-file env-docker \
	-v /home/lerubio@proteccion.local/desarrollo/application_default_credentials.json:/tmp/keys/gcp.json:ro \
	--env GOOGLE_APPLICATION_CREDENTIALS=/tmp/keys/gcp.json \
	us-east1-docker.pkg.dev/pro-ambiente-pruebas/airflow-pipelines/docker_imagen_escritura_sharepoint:latest
