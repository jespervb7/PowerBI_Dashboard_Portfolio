"""Resolve folders inside the NAS data root.

The NAS location comes from the ``PORTFOLIO_DATA_ROOT`` environment
variable, which can also be set in the repo's ``.env`` file.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

DATA_ROOT_ENV_VAR = "PORTFOLIO_DATA_ROOT"


def _data_root() -> Path:
    """Return the NAS data root from ``PORTFOLIO_DATA_ROOT``.

    Loads ``.env`` first (existing environment variables win).

    Raises:
        RuntimeError: If the variable is missing or the folder does not
            exist.
    """
    load_dotenv()
    value = os.environ.get(DATA_ROOT_ENV_VAR)
    if not value:
        raise RuntimeError(
            f"Environment variable {DATA_ROOT_ENV_VAR} is not set. "
            "Add it to your .env file (see .env.example)."
        )
    root = Path(value)
    if not root.is_dir():
        raise RuntimeError(
            f"{DATA_ROOT_ENV_VAR} does not point to an existing folder."
        )
    return root


def data_path(subpath: str | Path, *more: str | Path) -> Path:
    """Return a folder inside the NAS data root.

    The root comes from ``PORTFOLIO_DATA_ROOT``. The subpath is
    required, so every script states exactly which part of the data
    folder it uses.

    Examples::

        data_path("ING transactions")
        data_path("ING transactions", "2026")
        data_path("ING transactions/2026")

    Args:
        subpath: Path relative to the data root.
        *more: Further path parts, joined onto ``subpath``.

    Raises:
        ValueError: If the subpath is empty, absolute, or points
            outside the root.
        FileNotFoundError: If the resulting folder does not exist.
    """
    relative = Path(subpath, *more)
    shown = repr(str(relative))
    is_empty = str(relative) in ("", ".")
    if relative.is_absolute() or relative.drive or is_empty:
        raise ValueError(
            "Subpath must be a non-empty path relative to "
            f"{DATA_ROOT_ENV_VAR}, got {shown}."
        )
    if ".." in relative.parts:
        raise ValueError(f"Subpath {shown} must not contain '..'.")

    root = _data_root().resolve()
    folder = (root / relative).resolve()
    if folder == root or not folder.is_relative_to(root):
        raise ValueError(
            f"Subpath {shown} must point to a folder inside "
            f"{DATA_ROOT_ENV_VAR}."
        )
    if not folder.is_dir():
        raise FileNotFoundError(
            f"Folder {shown} does not exist under {DATA_ROOT_ENV_VAR}."
        )
    return folder
