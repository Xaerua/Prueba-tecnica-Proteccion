"""Limpieza y agregación de transacciones financieras con PySpark.

Todos los métodos devuelven DataFrames nuevos y nunca reasignan el DataFrame
recibido: los DataFrames de Spark son inmutables, y conservar el original
permite correr varios análisis sobre la misma fuente.
"""

from typing import Optional

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

CLIENT_COLUMN = "client_id"
REQUIRED_COLUMNS = (CLIENT_COLUMN, "amount", "quantity")
TOTAL_COLUMN = "total_amount"


class TransactionAnalyzer:
    """Análisis de transacciones a partir de un DataFrame de origen.

    La versión limpia se calcula una sola vez y queda en caché, porque la
    reutilizan todos los análisis; sin caché, cada acción volvería a leer la
    fuente (en producción, SQL Server).
    """

    def __init__(self, transactions: DataFrame):
        self._transactions = transactions
        self._clean: Optional[DataFrame] = None

    @property
    def transactions(self) -> DataFrame:
        """DataFrame original, tal como llegó."""
        return self._transactions

    # --- Limpieza --------------------------------------------------------
    def clean_data(self) -> DataFrame:
        """Tipifica, descarta filas incompletas y elimina duplicados.

        ``dropDuplicates()`` devuelve un DataFrame nuevo; el original lo
        llamaba sin asignar el resultado, por lo que no tenía efecto.
        """
        if self._clean is None:
            self._clean = (
                self._transactions.withColumn("amount", F.col("amount").cast("double"))
                .withColumn("quantity", F.col("quantity").cast("int"))
                .dropna(subset=list(REQUIRED_COLUMNS))
                .dropDuplicates()
                .cache()
            )
        return self._clean

    # --- Agregaciones ----------------------------------------------------
    def calculate_total_amount(self) -> DataFrame:
        """Gasto total por cliente: suma de ``amount * quantity``."""
        return (
            self.clean_data()
            .groupBy(CLIENT_COLUMN)
            .agg(F.sum(F.col("amount") * F.col("quantity")).alias(TOTAL_COLUMN))
        )

    def report_top_clients(self, num_clients: int = 5) -> DataFrame:
        """Los ``num_clients`` clientes con mayor gasto total.

        Reutiliza ``calculate_total_amount`` en lugar de repetir la agregación.
        """
        if num_clients < 1:
            raise ValueError("num_clients debe ser mayor que cero")
        return (
            self.calculate_total_amount()
            .orderBy(F.col(TOTAL_COLUMN).desc(), F.col(CLIENT_COLUMN))
            .limit(num_clients)
        )
