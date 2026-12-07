"""Metadata extraction for filesystem entries."""

import stat as stat_module
from pathlib import Path
from typing import Any


def read_metadata(path: str | Path) -> dict[str, Any]:
    """Read basic, non-content file metadata from the filesystem."""
    file_path = Path(path)
    stat = file_path.stat(follow_symlinks=False)
    attributes = getattr(stat, "st_file_attributes", 0)
    hidden_flag = getattr(stat, "FILE_ATTRIBUTE_HIDDEN", 0x2)
    return {
        "path": str(file_path),
        "name": file_path.name,
        "extension": file_path.suffix,
        "size_bytes": stat.st_size,
        "created_time": stat.st_ctime,
        "modified_time": stat.st_mtime,
        "is_directory": stat_module.S_ISDIR(stat.st_mode),
        "is_hidden": bool(attributes & hidden_flag)
        or file_path.name.startswith("."),
        "is_read_only": not bool(
            stat.st_mode
            & (stat_module.S_IWUSR | stat_module.S_IWGRP | stat_module.S_IWOTH)
        ),
    }
