"""Command-line entry point."""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

if __package__:
    from .filesystem import analyze_filesystem
    from .reports import write_reports
    from .scanners import scan_storage, scan_usb_devices
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from usb_inspector.filesystem import analyze_filesystem
    from usb_inspector.reports import write_reports
    from usb_inspector.scanners import scan_storage, scan_usb_devices


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="usb-inspector",
        description="Inventário USB e análise somente leitura de volumes no Windows.",
    )
    parser.add_argument(
        "--path",
        action="append",
        default=[],
        metavar="CAMINHO",
        help="diretório para analisar; pode ser informado mais de uma vez",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        metavar="PASTA",
        help="pasta de saída dos relatórios (padrão: reports)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        usb_devices = scan_usb_devices()
        storage = scan_storage()
        filesystem_analyses = [
            analyze_filesystem(path) for path in args.path
        ]
        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "usb_devices": usb_devices,
            "storage": storage,
            "filesystem_analyses": filesystem_analyses,
        }
        json_path, text_path = write_reports(report, Path(args.output_dir))
    except (OSError, RuntimeError) as error:
        print(f"Erro: {error}")
        return 1

    print(f"Dispositivos USB encontrados: {len(usb_devices)}")
    print(f"Unidades encontradas: {len(storage)}")
    print(f"Análises de diretório: {len(filesystem_analyses)}")
    print(f"Relatório JSON: {json_path}")
    print(f"Relatório TXT: {text_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
