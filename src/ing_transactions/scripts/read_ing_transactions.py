"""Read the raw ING exports from the NAS into one typed DataFrame.

Source folder: ``<PORTFOLIO_DATA_ROOT>/ING transactions``.
Only the raw ING exports (``<IBAN>_<dd-mm-yyyy>_<dd-mm-yyyy>.csv``)
are read; other CSVs in that folder, such as an earlier
``combined.csv``, are ignored.

Run with::

    uv run src/ing_transactions/scripts/read_ing_transactions.py
"""

from __future__ import annotations

import logging

import pandas as pd

from utils import data_path, hash_columns, read_csv_folder

logger = logging.getLogger(__name__)

SOURCE_FOLDER = "ING transactions"

# Raw ING exports are named:
# <IBAN>_<start dd-mm-yyyy>_<end dd-mm-yyyy>.csv
RAW_EXPORT_PATTERN = "*_??-??-????_??-??-????.csv"

# ING column name -> snake_case output column name
COLUMN_NAMES = {
    "Datum": "transaction_date",
    "Naam / Omschrijving": "description",
    "Rekening": "account",
    "Tegenrekening": "counterparty_account",
    "Code": "code",
    "Af Bij": "direction",
    "Bedrag (EUR)": "amount_eur",
    "Mutatiesoort": "transaction_type",
    "Mededelingen": "notes",
    "Saldo na mutatie": "balance_after_eur",
    "Tag": "tag",
}

# Raw ING columns that identify one transaction, used for row_hash.
# "Saldo na mutatie" (running balance) separates genuine repeats such
# as two identical payments on the same day. Free-text columns and the
# user-editable "Tag" are left out so re-exports hash the same.
HASH_COLUMNS = [
    "Rekening",
    "Datum",
    "Af Bij",
    "Bedrag (EUR)",
    "Saldo na mutatie",
]


def extract() -> pd.DataFrame:
    """Read every raw ING export as untyped text.

    Adds a ``source_file`` column. All columns are read as ``str`` and
    empty cells are kept as ``""`` so that pandas does no type
    guessing. ING uses decimal commas and ``yyyymmdd`` dates, and
    per-file inference would give columns different dtypes across
    files. All type conversion happens in ``transform``.
    """
    folder = data_path(SOURCE_FOLDER)
    return read_csv_folder(
        folder,
        pattern=RAW_EXPORT_PATTERN,
        sep=";",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )


def transform(raw: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to snake_case and convert dates and amounts.

    Adds:

    - ``row_hash``: SHA-256 of the raw ``HASH_COLUMNS`` values. The
      same transaction in different exports gets the same hash.
    - ``signed_amount_eur``: negative for money out (``Af``),
      positive for money in (``Bij``).
    """
    missing = set(COLUMN_NAMES) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing expected ING columns: {sorted(missing)}")

    # Hash the raw text before any conversion, so the hash does not
    # depend on how pandas parses or formats dates and amounts.
    raw = raw.assign(row_hash=hash_columns(raw, HASH_COLUMNS))
    df = raw.rename(columns=COLUMN_NAMES)

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"], format="%Y%m%d"
    )
    for column in ["amount_eur", "balance_after_eur"]:
        df[column] = pd.to_numeric(
            df[column].str.replace(",", ".", regex=False)
        )

    unknown_direction = ~df["direction"].isin(["Af", "Bij"])
    if unknown_direction.any():
        unknown_values = sorted(
            df.loc[unknown_direction, "direction"].unique()
        )
        raise ValueError(
            f"{unknown_direction.sum()} rows have an unexpected "
            f"'Af Bij' value: {unknown_values}"
        )
    df["signed_amount_eur"] = df["amount_eur"].where(
        df["direction"] == "Bij", -df["amount_eur"]
    )

    # Exports with overlapping date ranges contain the same
    # transactions twice. Report them here; deciding how to
    # deduplicate is a separate step.
    duplicates = df["row_hash"].duplicated(keep="first")
    if duplicates.any():
        logger.warning(
            "%d rows share a row_hash with an earlier row "
            "(same transaction in overlapping exports)",
            duplicates.sum(),
        )

    return df.sort_values(
        ["transaction_date", "source_file"], kind="stable"
    ).reset_index(drop=True)


def read_ing_transactions() -> pd.DataFrame:
    """Return all raw ING transactions as one typed DataFrame."""
    return transform(extract())


def main() -> None:
    """Read the ING transactions and log a summary.

    The summary shows the row count, date range and column types.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    df = read_ing_transactions()
    logger.info(
        "%d transactions from %s to %s",
        len(df),
        df["transaction_date"].min().date(),
        df["transaction_date"].max().date(),
    )
    logger.info("Column types:\n%s", df.dtypes.to_string())


if __name__ == "__main__":
    main()
