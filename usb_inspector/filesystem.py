"""Read-only filesystem traversal and file metadata collection."""

import os
from pathlib import Path
from typing import Any

from .metadata import read_metadata


def analyze_filesystem(root: str | Path) -> dict[str, Any]:
    """Collect directory and file metadata under one explicitly selected root."""
    root_path = Path(root).expanduser()
    if not root_path.exists():
        raise FileNotFoundError(f"Path does not exist: {root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root_path}")

    directories: list[str] = []
    files: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    def record_walk_error(error: OSError) -> None:
        errors.append(
            {
                "path": str(error.filename or root_path),
                "error": str(error),
            }
        )

    for current, dirnames, filenames in os.walk(
        root_path, topdown=True, onerror=record_walk_error, followlinks=False
    ):
        directories.extend(str(Path(current) / name) for name in dirnames)
        for name in filenames:
            path = Path(current) / name
            try:
                files.append(read_metadata(path))
            except OSError as error:
                errors.append({"path": str(path), "error": str(error)})

    return {
        "root": str(root_path.resolve()),
        "directories": directories,
        "files": files,
        "errors": errors,
    }
