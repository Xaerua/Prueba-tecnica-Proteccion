"""Pruebas de la orquestación del pipeline."""

from unittest.mock import MagicMock, patch

import main
from test_io import SETTINGS


def test_run_analysis_returns_one_result_per_table(transactions):
    results = main.run_analysis(transactions)

    assert list(results) == ["datos_limpios", "total_amount", "top_clients"]
    assert results["top_clients"].count() == 3


def test_save_results_writes_every_table(transactions):
    writer = MagicMock()

    main.save_results(main.run_analysis(transactions), SETTINGS, writer)

    tables = [call.args[1] for call in writer.call_args_list]
    assert tables == ["datos_limpios", "total_amount", "top_clients"]


def test_main_wires_secrets_reader_and_writer(transactions):
    with patch.object(main.Settings, "from_env", return_value=SETTINGS), patch.object(
        main.secretmanager, "SecretManagerServiceClient"
    ), patch.object(main, "get_secret", side_effect=["usuario", "clave"]), patch.object(
        main, "build_spark_session"
    ) as session, patch.object(
        main, "read_sql_server", return_value=transactions
    ) as reader, patch.object(
        main, "save_results"
    ) as saver:
        main.main()

    options = reader.call_args.args[1]
    assert (options["user"], options["password"]) == ("usuario", "clave")
    saver.assert_called_once()
    session.return_value.stop.assert_called_once()
