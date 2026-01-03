import pytest

from cfte.data import DataDownloadError, download_data


pytest.importorskip("yfinance")


def test_download_data_handles_error(monkeypatch):
    def _raise(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr("yfinance.download", _raise)
    result = download_data("SPY")
    assert result.data.empty
    assert "失敗" in result.message


def test_download_data_raise_on_error(monkeypatch):
    def _raise(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr("yfinance.download", _raise)
    try:
        download_data("SPY", raise_on_error=True)
    except DataDownloadError as exc:
        assert "失敗" in str(exc)
    else:
        raise AssertionError("Expected DataDownloadError")
