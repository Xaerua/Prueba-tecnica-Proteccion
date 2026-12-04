import datetime
import json
import os
import socket
import sys
from urllib.parse import urlparse
from google.api_core.exceptions import NotFound
from google.cloud import secretmanager, storage
from office365.runtime.auth.authentication_context import AuthenticationContext
from office365.sharepoint.client_context import ClientContext
import pandas as pd
import paramiko
from utils.bigquery import BigqueryManager
from TransactionAnalyzer import TransactionAnalyzer
from pyspark.sql import SparkSession
# Host: basedatossqlserber:db2 ip : 10.10.125.15
# Database: 
# Port: 1433
host=""
project_id = os.getenv('PROJECT')
nombre_objeto = os.getenv('NOMBRE_OBJETO')
client = secretmanager.SecretManagerServiceClient()                          
usuario = secretmanager.SecretManagerServiceClient()
rq = {"name": f"projects/{project_id}/secrets/usuario_oracle/versions/latest"}
response = client.access_secret_version(rq)
contraseña = secretmanager.SecretManagerServiceClient()
rq = {"name": f"projects/{project_id}/secrets/contrasena_oracle/versions/latest"}
response = client.access_secret_version(rq)
def get_sc_connection():
    query="SELECT * FROM LcsLog.dbo.ConferenceMessages"
    options = {
            "url":"jdbc:sqlserver://{host}:{port};databaseName={database}",
            "driver":"oracle.jdbc.driver.OracleDriver",
            "query": query,
            "user":usuario,
            "password":contraseña
            "fetchsize":500000,
            "block_size": 512  
        }
    spark = SparkSession\
    .builder\
    .appName('Connection-TestPostG')\
    .config('spark.jars', '/usr/local/lib/jars/')\
    .config("spark.sql.shuffle.partitions", "200")\
    .config("spark.network.timeout", "800s")\
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")\
    .config("spark.executor.memory", "12g")\
    .config("spark.executor.cores", "4")\
    .config("spark.driver.memory", "12g")\
    .getOrCreate()
    query="SELECT * FROM LcsLog.dbo.ConferenceMessages"
    print(f"options : {options}")
    df_muestras = spark.read.format("jdbc").options(**options).load()
    return datos_ejecutar

def guardar(df,tabla):
    gcs_output_path = "gs://proteccion-co-ingestas-dataproc/salida24"  # Replace with your desired GCS path
    tablas=f"pro-ambiente.sx_datos.{tabla}"
    df.write.format("bigquery") \
        .option("header",False) \
        .mode("overwrite") \
        .option('project','pro-ambiente')\
        .option("temporaryGcsBucket", gcs_output_path) \
        .option('table', tablas)\
        .save()


datos= get_sc_connection()
clase_transaccion = TransactionAnalyzer(datos)
data_limpia = clase_transaccion.clean_data(datos)
print("-------------------Datos limpia  ------------")
guardar(data_limpia,"datos_limpios")
print(data_limpia.show(5))
print("-------------------Datos limpia  ------------")
total_amount = clase_transaccion.calculate_total_amount(data_limpia)
guardar(total_amount, "total_amount")
print("-------------------Total Amount ------------")
print(total_amount.show(5))    
top_clients = clase_transaccion.report_top_clients(data_limpia, 5)
guardar(top_clients, "top_clients")
print("-------------------Top Clients ------------")
print(top_clients.show(5))


                    