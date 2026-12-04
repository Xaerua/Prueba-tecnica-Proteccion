"""Pruebas de limpieza y agregación de ``TransactionAnalyzer``."""

import pytest

from transaction_analyzer import TOTAL_COLUMN, TransactionAnalyzer


def test_clean_data_removes_duplicates_and_invalid_rows(transactions):
    clean = TransactionAnalyzer(transactions).clean_data()

    assert sorted(row.client_id for row in clean.collect()) == ["c1", "c2", "c3"]


def test_clean_data_does_not_modify_original(transactions):
    analyzer = TransactionAnalyzer(transactions)
    analyzer.clean_data()

    assert analyzer.transactions is transactions
    assert transactions.count() == 6


def test_clean_data_is_computed_once(transactions):
    analyzer = TransactionAnalyzer(transactions)

    assert analyzer.clean_data() is analyzer.clean_data()


def test_clean_data_casts_numeric_columns(transactions):
    types = dict(TransactionAnalyzer(transactions).clean_data().dtypes)

    assert types["amount"] == "double"
    assert types["quantity"] == "int"


def test_calculate_total_amount_multiplies_amount_by_quantity(transactions):
    result = TransactionAnalyzer(transactions).calculate_total_amount()

    totals = {row.client_id: row[TOTAL_COLUMN] for row in result.collect()}
    assert totals == {"c1": 20.0, "c2": 5.0, "c3": 100.0}


def test_report_top_clients_orders_and_limits(transactions):
    result = TransactionAnalyzer(transactions).report_top_clients(2)

    assert [row.client_id for row in result.collect()] == ["c3", "c1"]


def test_report_top_clients_rejects_non_positive_limit(transactions):
    with pytest.raises(ValueError):
        TransactionAnalyzer(transactions).report_top_clients(0)
