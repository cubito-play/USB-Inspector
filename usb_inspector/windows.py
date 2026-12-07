"""Small helpers for querying Windows through built-in PowerShell cmdlets."""

import json
import shutil
import subprocess
from typing import Any


def run_powershell_json(script: str) -> list[dict[str, Any]]:
    """Run a read-only PowerShell query and return its JSON array result."""
    if shutil.which("powershell.exe") is None:
        raise RuntimeError("Windows PowerShell (powershell.exe) was not found.")

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            script,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip()
        raise RuntimeError(f"PowerShell query failed: {message}")

    output = completed.stdout.strip()
    if not output:
        return []

    result = json.loads(output)
    if isinstance(result, dict):
        return [result]
    if isinstance(result, list):
        return result
    raise RuntimeError("PowerShell query returned an unexpected JSON value.")
