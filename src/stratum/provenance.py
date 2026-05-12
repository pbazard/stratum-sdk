"""Provenance module — cryptographic proof and lineage verification."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from stratum.client import StratumClient


class ProvenanceMixin:
    """Mixin providing provenance and lineage methods to StratumClient."""

    def lineage(
        self: StratumClient,
        name: str,
        date: str | None = None,
    ) -> dict[str, Any]:
        """Get the lineage DAG for a signal or dataset.

        Args:
            name: Signal or dataset identifier.
            date: Specific date to trace lineage for. Defaults to latest.

        Returns:
            Dict containing the lineage chain from source to output.
        """
        params: dict[str, Any] = {}
        if date:
            params["date"] = date

        return self._get(f"/lineage/{name}", params=params)

    def verify(
        self: StratumClient,
        name: str,
        date: str,
        expected_hash: str | None = None,
    ) -> dict[str, Any]:
        """Verify the cryptographic provenance of a signal.

        Args:
            name: Signal identifier.
            date: Date to verify.
            expected_hash: Optional expected hash to check against.

        Returns:
            Verification result with signature validity, lineage chain, and TSA status.
        """
        payload: dict[str, Any] = {"signal": name, "date": date}
        if expected_hash:
            payload["expected_hash"] = expected_hash

        response = self._http.post("/provenance/verify", json=payload)
        response.raise_for_status()
        return response.json()

    def download_audit_bundle(
        self: StratumClient,
        name: str,
        period: str,
        dest: str | Path | None = None,
    ) -> Path:
        """Download an audit bundle for a signal.

        Args:
            name: Signal identifier.
            period: Time period (e.g., "2026Q1", "2026-03")
            dest: Destination path. Defaults to ~/.stratum/cache/bundles/{name}_{period}.zip

        Returns:
            Path to the downloaded audit bundle zip.
        """
        data = self._get(f"/provenance/bundle/{name}", params={"period": period})
        presigned_url = data["url"]

        if dest is None:
            dest = self._cache_dir / "bundles" / f"{name}_{period}.zip"

        return self._download_parquet(presigned_url, Path(dest))
