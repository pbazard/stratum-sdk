<div align="center">

# stratum-sdk

[![CI](https://github.com/pbazard/stratum-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/pbazard/stratum-sdk/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/stratum-sdk)](https://pypi.org/project/stratum-sdk/)
[![Python](https://img.shields.io/pypi/pyversions/stratum-sdk)](https://pypi.org/project/stratum-sdk/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Python SDK for Stratum — a quantitative data lake with cryptographic provenance.**

Access pre-computed macro signals and clean normalized datasets directly from your notebook.

</div>

---

## Install

```bash
pip install stratum-sdk
```

## Quick Start

```python
import stratum

client = stratum.connect(api_key="sk_...")

# Pre-computed signals
df = client.signal("yield_curve_inversion", start="2020-01-01")

# Clean normalized datasets
df = client.dataset("fred_rates", columns=["DGS10", "DGS2", "T10Y2Y"])

# Mix them
momentum = client.signal("macro_momentum")
spread = client.dataset("fred_rates", columns=["T10Y2Y"])
my_alpha = spread["T10Y2Y"].rolling(20).mean() * momentum["score"]
```

## Features

- **Returns DataFrames** — pandas by default, polars optional
- **Signals** — Pre-computed quantitative signals (yield curve, macro momentum, credit stress, etc.)
- **Datasets** — Clean normalized data from 30+ macro sources (FRED, ECB, BIS, etc.)
- **Provenance** — Cryptographic proof of data lineage (Professional+ tier)
- **Bulk downloads** — Parquet files via presigned URLs
- **Local caching** — Automatic cache with TTL matching data refresh schedules

## Authentication

Set your API key via any of:

```python
# 1. Explicit
client = stratum.connect(api_key="sk_...")

# 2. Environment variable
export STRATUM_API_KEY=sk_...

# 3. Config file
echo "api_key = sk_..." > ~/.stratum/config
```

## Provenance (Compliance tier)

```python
# Trace lineage for any signal
lineage = client.lineage("yield_curve_inversion", date="2026-03-15")

# Cryptographic verification
result = client.verify("yield_curve_inversion", date="2026-03-15")
assert result["verified"] is True

# Download audit bundle for regulators
client.download_audit_bundle("yield_curve_inversion", period="2026Q1")
```

## License

MIT
