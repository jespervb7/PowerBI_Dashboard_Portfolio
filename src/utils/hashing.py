"""Build stable hash keys from DataFrame columns."""

from __future__ import annotations

import hashlib

import pandas as pd

# ASCII "unit separator": never appears in normal text, so joined
# values cannot run into each other ("1" + "23" vs "12" + "3").
SEPARATOR = "\x1f"


def hash_columns(df: pd.DataFrame, columns: list[str]) -> pd.Series:
    """Return a SHA-256 hex digest per row, built from ``columns``.

    Values are hashed as text, in the order given, so hash the raw
    source values before any type conversion. The same values always
    give the same hash, across runs and machines.

    Args:
        df: DataFrame that holds the columns.
        columns: Columns that together identify a row.

    Raises:
        ValueError: If ``columns`` is empty or a column is missing.
    """
    if not columns:
        raise ValueError("At least one column is needed to build a hash.")
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Columns not found for hashing: {missing}")

    joined = df[columns].astype(str).agg(SEPARATOR.join, axis=1)
    return joined.map(
        lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()
    )
