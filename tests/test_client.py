import pytest
import respx
from httpx import Response

import stratum
from stratum.config import Config


@pytest.fixture
def client():
    config = Config(api_key="sk_test_key", base_url="https://api.test.stratum.dev/v1")
    c = stratum.StratumClient(config=config)
    yield c
    c.close()


class TestConnect:
    def test_connect_with_explicit_key(self, monkeypatch):
        monkeypatch.delenv("STRATUM_API_KEY", raising=False)
        c = stratum.connect(api_key="sk_explicit", base_url="https://test.local")
        assert c._config.api_key == "sk_explicit"
        c.close()

    def test_connect_from_env_var(self, monkeypatch):
        monkeypatch.setenv("STRATUM_API_KEY", "sk_from_env")
        c = stratum.connect(base_url="https://test.local")
        assert c._config.api_key == "sk_from_env"
        c.close()

    def test_connect_raises_without_key(self, monkeypatch):
        monkeypatch.delenv("STRATUM_API_KEY", raising=False)
        with pytest.raises(ValueError, match="No API key found"):
            stratum.connect(base_url="https://test.local")


class TestSignals:
    @respx.mock
    def test_list_signals(self, client):
        respx.get("https://api.test.stratum.dev/v1/signals").mock(
            return_value=Response(200, json={
                "signals": [
                    {"name": "yield_curve_inversion", "domain": "rates", "frequency": "daily"},
                    {"name": "macro_momentum", "domain": "macro", "frequency": "weekly"},
                ]
            })
        )

        df = client.list_signals()
        assert len(df) == 2
        assert "yield_curve_inversion" in df["name"].values

    @respx.mock
    def test_signal_returns_dataframe(self, client):
        respx.get("https://api.test.stratum.dev/v1/signals/macro_momentum").mock(
            return_value=Response(200, json={
                "data": [
                    {"date": "2026-01-01", "score": 0.7},
                    {"date": "2026-01-02", "score": 0.8},
                ]
            })
        )

        df = client.signal("macro_momentum", start="2026-01-01")
        assert len(df) == 2
        assert df.index.name == "date"
        assert "score" in df.columns


class TestDatasets:
    @respx.mock
    def test_list_datasets(self, client):
        respx.get("https://api.test.stratum.dev/v1/datasets").mock(
            return_value=Response(200, json={
                "datasets": [
                    {"name": "fred_rates", "domain": "rates", "frequency": "daily"},
                ]
            })
        )

        df = client.list_datasets()
        assert len(df) == 1
        assert df.iloc[0]["name"] == "fred_rates"

    @respx.mock
    def test_dataset_with_columns(self, client):
        respx.get("https://api.test.stratum.dev/v1/datasets/fred_rates").mock(
            return_value=Response(200, json={
                "data": [
                    {"date": "2026-01-01", "DGS10": 4.5, "DGS2": 4.2},
                    {"date": "2026-01-02", "DGS10": 4.6, "DGS2": 4.3},
                ]
            })
        )

        df = client.dataset("fred_rates", columns=["DGS10", "DGS2"], start="2026-01-01")
        assert "DGS10" in df.columns
        assert "DGS2" in df.columns
        assert len(df) == 2


class TestProvenance:
    @respx.mock
    def test_lineage(self, client):
        respx.get("https://api.test.stratum.dev/v1/lineage/macro_momentum").mock(
            return_value=Response(200, json={
                "signal": "macro_momentum",
                "chain": [
                    {"stage": "bronze", "source": "fred", "inputs": ["GDP", "INDPRO"]},
                    {"stage": "silver", "source": "fred"},
                    {"stage": "gold", "signal": "macro_momentum"},
                ]
            })
        )

        result = client.lineage("macro_momentum")
        assert len(result["chain"]) == 3

    @respx.mock
    def test_verify(self, client):
        respx.post("https://api.test.stratum.dev/v1/provenance/verify").mock(
            return_value=Response(200, json={
                "verified": True,
                "signatures_valid": True,
                "tsa_verified": True,
            })
        )

        result = client.verify("macro_momentum", date="2026-03-15")
        assert result["verified"] is True
