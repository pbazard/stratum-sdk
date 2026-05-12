"""Main Stratum client — entry point for all SDK operations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx

from stratum.config import Config, load_config
from stratum.datasets import DatasetsMixin
from stratum.provenance import ProvenanceMixin
from stratum.signals import SignalsMixin


def connect(
    api_key: str | None = None,
    base_url: str | None = None,
) -> StratumClient:
    """Create a connected Stratum client.

    Args:
        api_key: API key. If None, reads from STRATUM_API_KEY env var or ~/.stratum/config.
        base_url: Override the API base URL (useful for development).

    Returns:
        A configured StratumClient instance.
    """
    config = load_config(api_key=api_key, base_url=base_url)
    return StratumClient(config=config)


class StratumClient(DatasetsMixin, SignalsMixin, ProvenanceMixin):
    """Stratum API client.

    Provides access to signals, datasets, and provenance data
    from the Stratum quantitative data lake.
    """

    def __init__(self, config: Config) -> None:
        self._config = config
        self._http = httpx.Client(
            base_url=config.base_url,
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "User-Agent": "stratum-sdk/0.1.0",
            },
            timeout=30.0,
        )
        self._cache_dir = config.cache_dir

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Make an authenticated GET request."""
        response = self._http.get(path, params=params)
        response.raise_for_status()
        return response.json()

    def _download_parquet(self, url: str, dest: Path) -> Path:
        """Download a Parquet file from a presigned URL."""
        dest.parent.mkdir(parents=True, exist_ok=True)
        with self._http.stream("GET", url) as response:
            response.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in response.iter_bytes(chunk_size=8192):
                    f.write(chunk)
        return dest

    def close(self) -> None:
        """Close the HTTP connection."""
        self._http.close()

    def __enter__(self) -> StratumClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
