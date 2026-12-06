#!/usr/bin/env python3
"""
Convert Canon .CR3 RAW scans (in ./cr3) and .tif/.tiff flatbed scans (in ./tif)
to web-ready .jpg files inside ./jpg/, preserving orientation and skipping
already-converted files unless --overwrite is passed.

Usage:
    python scripts/convert_to_jpg.py
    python scripts/convert_to_jpg.py --quality 75 --jobs 8
    python scripts/convert_to_jpg.py --overwrite
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import rawpy
from PIL import Image, ImageOps


def convert_one(
    src_path: Path,
    dst_path: Path,
    kind: str,
    quality: int,
    user_flip: int,
    overwrite: bool,
) -> tuple[str, str, int]:
    """Convert a single .CR3 or .tif file to .jpg. Returns (filename, status, bytes)."""
    if dst_path.exists() and not overwrite:
        return (src_path.name, "skipped", dst_path.stat().st_size)

    tmp_path = dst_path.with_suffix(".jpg.tmp")
    try:
        if kind == "cr3":
            with rawpy.imread(str(src_path)) as raw:
                rgb = raw.postprocess(use_camera_wb=True, user_flip=user_flip)
                img = Image.fromarray(rgb)
                img.save(tmp_path, format="JPEG", quality=quality, optimize=True)
        elif kind == "tif":
            with Image.open(src_path) as im:
                img = ImageOps.exif_transpose(im).convert("RGB")
                img.save(tmp_path, format="JPEG", quality=quality, optimize=True)
        else:
            raise ValueError(f"Unsupported kind: {kind}")

        os.replace(tmp_path, dst_path)
        return (src_path.name, "converted", dst_path.stat().st_size)
    except Exception as exc:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        return (src_path.name, f"error: {exc}", 0)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Batch convert cr3/*.CR3 and tif/*.tif files to jpg/*.jpg"
    )
    parser.add_argument(
        "--cr3-dir",
        type=Path,
        default=repo_root / "cr3",
        help="Directory containing .CR3 files (default: ./cr3)",
    )
    parser.add_argument(
        "--tif-dir",
        type=Path,
        default=repo_root / "tif",
        help="Directory containing .tif/.tiff files (default: ./tif)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=repo_root / "jpg",
        help="Output directory for .jpg files (default: ./jpg)",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=75,
        help="JPEG quality 1-95 (default: 75)",
    )
    parser.add_argument(
        "--flip",
        type=int,
        default=5,
        help="LibRaw user_flip orientation for .CR3 (-1=auto/EXIF, 0=none, 3=180, 5=90 CCW, 6=90 CW; default: 5)",
    )
    parser.add_argument(
        "--jobs",
        "-j",
        type=int,
        default=min(8, os.cpu_count() or 4),
        help="Parallel worker processes (default: min(8, CPU count))",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing .jpg files in output-dir",
    )
    args = parser.parse_args()

    tasks: list[tuple[Path, str]] = []
    if args.cr3_dir.is_dir():
        cr3_files = sorted(
            p for p in args.cr3_dir.iterdir()
            if p.is_file() and p.suffix.lower() == ".cr3"
        )
        tasks.extend((p, "cr3") for p in cr3_files)

    if args.tif_dir.is_dir():
        tif_files = sorted(
            p for p in args.tif_dir.iterdir()
            if p.is_file() and p.suffix.lower() in (".tif", ".tiff")
        )
        tasks.extend((p, "tif") for p in tif_files)

    if not tasks:
        print(f"No .CR3 or .tif files found in {args.cr3_dir} or {args.tif_dir}")
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    total = len(tasks)
    cr3_n = sum(1 for _, k in tasks if k == "cr3")
    tif_n = sum(1 for _, k in tasks if k == "tif")
    print(
        f"Found {total} file(s) ({cr3_n} .CR3, {tif_n} .tif) | "
        f"quality={args.quality} | cr3_flip={args.flip} | jobs={args.jobs}"
    )

    t0 = time.monotonic()
    converted = 0
    skipped = 0
    errors = 0
    total_bytes = 0

    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = {
            pool.submit(
                convert_one,
                src,
                args.output_dir / f"{src.stem}.jpg",
                kind,
                args.quality,
                args.flip,
                args.overwrite,
            ): src
            for src, kind in tasks
        }
        for idx, fut in enumerate(as_completed(futures), start=1):
            name, status, size = fut.result()
            total_bytes += size
            if status == "converted":
                converted += 1
            elif status == "skipped":
                skipped += 1
            else:
                errors += 1
                print(f"\n[ERROR] {name}: {status}", file=sys.stderr)

            if idx % 10 == 0 or idx == total:
                elapsed = time.monotonic() - t0
                print(
                    f"\rProgress: {idx}/{total} | converted={converted} skipped={skipped} errors={errors} | {elapsed:.1f}s",
                    end="",
                    flush=True,
                )

    print()
    elapsed = time.monotonic() - t0
    print(
        f"Done in {elapsed:.1f}s — converted={converted}, skipped={skipped}, errors={errors}, "
        f"output={total_bytes / (1024 * 1024):.1f} MB"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
