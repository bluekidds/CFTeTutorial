import importlib


def test_import_package():
    assert importlib.import_module("cfte")
    assert importlib.import_module("cfte.data")
    assert importlib.import_module("cfte.indicators")
    assert importlib.import_module("cfte.backtest")
