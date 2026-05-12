"""Datasets module — access clean normalized data for custom analysis."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

if TYPE_CHECKING:
    from stratum.client import StratumClient


class DatasetsMixin:
    """Mixin providing dataset access methods to StratumClient."""

    def list_datasets(self: StratumClient) -> pd.DataFrame:
        """List all available datasets.

        Returns:
            DataFrame with columns: name, domain, frequency, columns, row_count, last_updated
        """
        data = self._get("/datasets")
        return pd.DataFrame(data["datasets"])

    def dataset(
        self: StratumClient,
        name: str,
        start: str | None = None,
        end: str | None = None,
        columns: list[str] | None = None,
    ) -> pd.DataFrame:
        """Get a dataset as a DataFrame.

        Args:
            name: Dataset identifier (e.g., "fred_rates", "ecb_monetary")
            start: Start date (ISO format)
            end: End date (ISO format). Defaults to latest available.
            columns: Specific columns to return. None returns all.

        Returns:
            DataFrame indexed by date with the requested data.
        """
        params: dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        if columns:
            params["columns"] = ",".join(columns)

        data = self._get(f"/datasets/{name}", params=params)
        df = pd.DataFrame(data["data"])

        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            df = df.set_index("date")

        return df

    def download_dataset(
        self: StratumClient,
        name: str,
        dest: str | Path | None = None,
    ) -> Path:
        """Download full dataset as a Parquet file.

        Args:
            name: Dataset identifier.
            dest: Destination path. Defaults to ~/.stratum/cache/{name}.parquet

        Returns:
            Path to the downloaded Parquet file.
        """
        data = self._get(f"/datasets/{name}/download")
        presigned_url = data["url"]

        if dest is None:
            dest = self._cache_dir / "datasets" / f"{name}.parquet"

        return self._download_parquet(presigned_url, Path(dest))
