#!/usr/bin/env python3
"""Compare generated OnePlus DTBOs with user-supplied stock DTBO files.

Usage:
  python3 scripts/delta/compare-stock-dtbo.py --stock-dir /path/to/stock --built-dir out/arch/arm64/boot/dts --report stock-dtbo-report

Stock files must be arranged in vendor-number subdirectories (18857/, 18865/,
19801/, 19863/) and retain their original DTBO filenames. This tool does not
select overlays or prove that a device will boot.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

EXPECTED = {
    "18857": ["sm8150-mtp-overlay.dtbo", "guacamoleb-overlay-t0.dtbo"],
    "18865": [
        "sm8150-mtp-overlay.dtbo",
        "sm8150-mtp-overlay-t0.dtbo",
        "sm8150-mtp-overlay-evt-pvt-dvt.dtbo",
        "sm8150-mtp-overlay-evt-pvt-dvt-second.dtbo",
    ],
    "19801": [
        "sm8150-mtp-overlay.dtbo",
        "sm8150-mtp-overlay-t0.dtbo",
        "sm8150-mtp-overlay-evt-pvt-dvt.dtbo",
    ],
    "19863": [
        "sm8150-mtp-overlay.dtbo",
        "sm8150-mtp-overlay-t0.dtbo",
        "sm8150-mtp-overlay-evt-pvt-dvt.dtbo",
        "sm8150-mtp-overlay-evt-pvt-dvt-second.dtbo",
    ],
}


def decompile(path: Path) -> list[str]:
    result = subprocess.run(
        ["dtc", "-I", "dtb", "-O", "dts", str(path)],
        check=True, capture_output=True, text=True,
    )
    # Ignore formatting-only differences while preserving node/property order.
    return [re.sub(r"\s+", " ", line.strip()) for line in result.stdout.splitlines() if line.strip()]


def metadata(lines: list[str]) -> dict[str, str | None]:
    joined = "\n".join(lines)
    result: dict[str, str | None] = {}
    for prop in ("model", "compatible", "oplus,dtsi_no", "oplus,pcb_range"):
        match = re.search(rf"\b{re.escape(prop)}\s*=\s*(.*?);", joined)
        result[prop] = match.group(1) if match else None
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock-dir", required=True, type=Path)
    parser.add_argument("--built-dir", default=Path("out/arch/arm64/boot/dts"), type=Path)
    parser.add_argument("--report", default=Path("stock-dtbo-report"), type=Path)
    args = parser.parse_args()

    args.report.mkdir(parents=True, exist_ok=True)
    summary = []
    failures = []
    for vendor, filenames in EXPECTED.items():
        for filename in filenames:
            stock = args.stock_dir / vendor / filename
            built = args.built_dir / vendor / filename
            key = f"{vendor}/{filename}"
            if not stock.is_file():
                summary.append({"file": key, "status": "stock_missing"})
                continue
            if not built.is_file():
                failures.append(f"{key}: generated DTBO missing: {built}")
                summary.append({"file": key, "status": "built_missing"})
                continue
            try:
                stock_lines, built_lines = decompile(stock), decompile(built)
            except subprocess.CalledProcessError as exc:
                failures.append(f"{key}: dtc failed: {exc.stderr.strip()}")
                summary.append({"file": key, "status": "decompile_failed"})
                continue

            safe_name = f"{vendor}-{filename}.diff"
            diff = list(difflib.unified_diff(
                stock_lines, built_lines,
                fromfile=f"stock/{key}", tofile=f"built/{key}", lineterm="",
            ))
            (args.report / safe_name).write_text("\n".join(diff) + ("\n" if diff else ""))
            stock_meta, built_meta = metadata(stock_lines), metadata(built_lines)
            summary.append({
                "file": key,
                "status": "identical" if not diff else "different",
                "stock_metadata": stock_meta,
                "built_metadata": built_meta,
                "diff_file": safe_name,
            })

    (args.report / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(f"Detailed diffs and summary written to: {args.report}")
    print("Missing stock files are reported as stock_missing, not treated as matches.")
    print("A textual DTBO match is not proof of correct bootloader overlay selection.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
