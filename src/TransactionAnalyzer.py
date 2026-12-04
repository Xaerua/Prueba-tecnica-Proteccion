from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum

class TransactionAnalyzer:
    def __init__(self, spark):
        self.spark = spark

    def load_data(self, filepath):
        df = self.spark.read.option("header", True).csv(filepath)
        return df
    
    def clean_data(self, dataframe):
        dataframe = dataframe.dropna()
        dataframe.drop_duplicates()
        return dataframe

    def calculate_total_amount(self, dataframe):
        dataframe = dataframe.withColumn("total", col("amount") * col("quantity"))
        total_amount = dataframe.groupBy("client_id").agg(spark_sum("total")).collect()
        return total_amount

    def report_top_clients(dataframe, num_clients):
        top_clients = dataframe.groupBy("client_id").agg(spark_sum("amount").alias("total_spent"))
        sorted_df = top_clients.orderBy("total_spent", ascending=False)
        sorted_df.show(num_clients)
        return sorted_df

# Código de ejecución
spark = SparkSession.builder.getOrCreate()
analyzer = TransactionAnalyzer(spark)

dataframe = analyzer.load_data("transactions.csv")
cleaned = analyzer.clean_data(dataframe)

analyzer.calculate_total_amount(cleaned)
analyzer.report_top_clients(cleaned, 5)
