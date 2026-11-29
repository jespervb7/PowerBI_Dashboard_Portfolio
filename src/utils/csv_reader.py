"""Read and combine CSV files from a folder.

Use :func:`utils.paths.data_path` to get a folder inside the NAS data
root.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def read_csv_folder(
    folder: Path,
    pattern: str = "*.csv",
    exclude: set[str] | None = None,
    **read_csv_kwargs: object,
) -> pd.DataFrame:
    """Read all matching CSV files in ``folder`` into one DataFrame.

    Each row gets a ``source_file`` column with the name of the file it
    came from. Files are read in sorted order, so the result is
    reproducible.

    Args:
        folder: Folder that contains the CSV files.
        pattern: Glob pattern for the files to read.
        exclude: File names to skip (for example an earlier combined
            output).
        **read_csv_kwargs: Passed on to :func:`pandas.read_csv`
            (for example ``sep=";"`` or ``dtype=str``).

    Raises:
        FileNotFoundError: If no matching files are found.
        ValueError: If the files do not all have the same columns.
    """
    exclude = exclude or set()
    files = sorted(
        f
        for f in folder.glob(pattern)
        if f.is_file() and f.name not in exclude
    )
    if not files:
        raise FileNotFoundError(
            f"No files matching {pattern!r} in {folder.name!r}."
        )

    frames: list[pd.DataFrame] = []
    expected_columns: list[str] | None = None
    for file in files:
        frame = pd.read_csv(file, **read_csv_kwargs)
        columns = list(frame.columns)
        if expected_columns is None:
            expected_columns = columns
        elif columns != expected_columns:
            raise ValueError(
                f"{file.name} has columns {columns}, "
                f"expected {expected_columns}."
            )
        frame["source_file"] = file.name
        frames.append(frame)
        logger.info("Read %d rows from %s", len(frame), file.name)

    combined = pd.concat(frames, ignore_index=True)
    logger.info("Read %d rows from %d files", len(combined), len(files))
    return combined
