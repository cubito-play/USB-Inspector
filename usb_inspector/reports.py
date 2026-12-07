"""JSON and plain-text report generation."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any


def write_reports(
    report: dict[str, Any], output_dir: str | Path
) -> tuple[Path, Path]:
    """Write JSON and TXT reports and return their paths."""
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = directory / f"usb_inspector_{timestamp}.json"
    text_path = directory / f"usb_inspector_{timestamp}.txt"

    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    text_path.write_text(_format_text_report(report), encoding="utf-8")
    return json_path, text_path


def _format_text_report(report: dict[str, Any]) -> str:
    lines = [
        "USB Inspector",
        f"Gerado em: {report['generated_at']}",
        "",
        f"Dispositivos USB: {len(report['usb_devices'])}",
    ]
    for device in report["usb_devices"]:
        lines.extend(
            [
                f"  - {device.get('Name') or '(sem nome)'}",
                f"    Fabricante: {device.get('Manufacturer') or 'Desconhecido'}",
                f"    VID/PID: {device.get('VendorId') or '----'}"
                f":{device.get('ProductId') or '----'}",
                f"    Identificador: {device.get('PNPDeviceID') or 'N/D'}",
            ]
        )

    lines.extend(["", f"Unidades de armazenamento: {len(report['storage'])}"])
    for volume in report["storage"]:
        size = volume.get("Size")
        free = volume.get("FreeSpace")
        lines.append(
            f"  - {volume.get('DeviceID') or 'N/D'} "
            f"{volume.get('VolumeName') or ''} "
            f"[{volume.get('FileSystem') or 'FS desconhecido'}]"
        )
        lines.append(f"    Tamanho: {_format_bytes(size)}; livre: {_format_bytes(free)}")

    for analysis in report["filesystem_analyses"]:
        lines.extend(
            [
                "",
                f"Análise: {analysis['root']}",
                f"  Diretórios: {len(analysis['directories'])}",
                f"  Arquivos: {len(analysis['files'])}",
                f"  Erros de leitura: {len(analysis['errors'])}",
            ]
        )
        for error in analysis["errors"]:
            lines.append(f"    Erro em {error['path']}: {error['error']}")
    return "\n".join(lines) + "\n"


def _format_bytes(value: Any) -> str:
    if value is None:
        return "N/D"
    return f"{int(value):,} bytes"
