# Imagen del pipeline de transacciones: Python 3.12 + Java 17 para PySpark.
# Se fija bookworm porque es la versión de Debian que trae openjdk-17.
FROM python:3.12-slim-bookworm

# --- Sistema: Java es obligatorio para que PySpark levante la JVM ---------
RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# --- Dependencias de Python (capa separada para aprovechar la caché) -------
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Conectores de Spark: driver JDBC de SQL Server y conector de BigQuery -
# Se copian al directorio de JAR de PySpark para que queden en el classpath
# sin configurar spark.jars.
ARG MAVEN=https://repo1.maven.org/maven2
ARG SPARK_JARS=/usr/local/lib/python3.12/site-packages/pyspark/jars/
ADD --chmod=644 ${MAVEN}/com/microsoft/sqlserver/mssql-jdbc/12.8.1.jre11/mssql-jdbc-12.8.1.jre11.jar ${SPARK_JARS}
ADD --chmod=644 ${MAVEN}/com/google/cloud/spark/spark-bigquery-with-dependencies_2.12/0.41.0/spark-bigquery-with-dependencies_2.12-0.41.0.jar ${SPARK_JARS}

# --- Código de la aplicación y usuario sin privilegios ---------------------
COPY src/ .
RUN useradd --create-home appuser
USER appuser

CMD ["python", "main.py"]
