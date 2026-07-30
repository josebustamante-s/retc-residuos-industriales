from __future__ import annotations

import argparse
import json
import shutil

from .config import (
    OUTPUT_DIR,
    POWERBI_DIR,
    PROCESSED_DIR,
    RAW_DIR,
    RAW_FILENAME,
)
from .io import download_snapshot
from .pipeline import run_transform


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Pipeline RETC de residuos industriales 2024"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    download = subparsers.add_parser("download")
    download.add_argument("--force", action="store_true")
    subparsers.add_parser("transform")
    pipeline = subparsers.add_parser("pipeline")
    pipeline.add_argument("--force-download", action="store_true")
    subparsers.add_parser("clean")
    return parser


def _clean() -> None:
    for directory in (PROCESSED_DIR, POWERBI_DIR, OUTPUT_DIR):
        if directory.exists():
            for path in directory.iterdir():
                if path.name == ".gitkeep":
                    continue
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()


def main() -> None:
    args = _parser().parse_args()
    if args.command == "download":
        path = download_snapshot(force=args.force)
        print(path)
        return
    if args.command == "transform":
        raw_path = RAW_DIR / RAW_FILENAME
        if not raw_path.exists():
            raise SystemExit("Falta el snapshot raw; ejecute `make download`.")
        quality = run_transform(raw_path)
        print(json.dumps(quality, ensure_ascii=False, indent=2, default=str))
        return
    if args.command == "pipeline":
        path = download_snapshot(force=args.force_download)
        quality = run_transform(path)
        print(json.dumps(quality, ensure_ascii=False, indent=2, default=str))
        return
    if args.command == "clean":
        _clean()


if __name__ == "__main__":
    main()
