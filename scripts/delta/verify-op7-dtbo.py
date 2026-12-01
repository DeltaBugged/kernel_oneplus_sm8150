#!/usr/bin/env python3
"""Validate compiled OP7-series DTBO metadata against its checked-in DTS source.

This is a structural/source consistency check only. It does not establish stock
firmware equivalence, bootloader overlay selection, or physical device support.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out/arch/arm64/boot/dts"

# (vendor project, source DTS, output DTBO, expected OPlus DTSI number,
#  expected PCB range, expected model fragment)
TARGETS = [
    ("18857", "sm8150-mtp-overlay", "sm8150-mtp-overlay", 18857, (12, 55), "18857"),
    ("18857", "guacamoleb-overlay-t0", "guacamoleb-overlay-t0", 18857, (12, 55), "18857"),
    ("18865", "sm8150-mtp-overlay", "sm8150-mtp-overlay", 18821, (0, 55), "18821"),
    ("18865", "sm8150-mtp-overlay-t0", "sm8150-mtp-overlay-t0", 18865, (0, 12), "18865 T0 11"),
    ("18865", "sm8150-mtp-overlay-evt-pvt-dvt", "sm8150-mtp-overlay-evt-pvt-dvt", 18865, (12, 43), "18865 EVT PVT DVT"),
    ("18865", "sm8150-mtp-overlay-evt-pvt-dvt-second", "sm8150-mtp-overlay-evt-pvt-dvt-second", 18865, (43, 55), "18865 EVT PVT DVT second"),
    ("19801", "sm8150-mtp-overlay", "sm8150-mtp-overlay", 18821, (0, 55), "18821"),
    ("19801", "sm8150-mtp-overlay-t0", "sm8150-mtp-overlay-t0", 19801, (0, 12), "19801 T0 11"),
    ("19801", "sm8150-mtp-overlay-evt-pvt-dvt", "sm8150-mtp-overlay-evt-pvt-dvt", 19801, (12, 55), "19801 EVT PVT DVT"),
    ("19863", "sm8150-mtp-overlay", "sm8150-mtp-overlay", 18821, (0, 55), "18821"),
    ("19863", "sm8150-mtp-overlay-t0", "sm8150-mtp-overlay-t0", 19863, (0, 12), "19863 T0 11"),
    ("19863", "sm8150-mtp-overlay-evt-pvt-dvt", "sm8150-mtp-overlay-evt-pvt-dvt", 19863, (12, 43), "19863 EVT PVT DVT"),
    ("19863", "sm8150-mtp-overlay-evt-pvt-dvt-second", "sm8150-mtp-overlay-evt-pvt-dvt-second", 19863, (43, 55), "19863 EVT PVT DVT second"),
]


def scalar(text: str, prop: str) -> int:
    match = re.search(rf"\b{re.escape(prop)}\s*=\s*<\s*(0x[0-9a-fA-F]+|[0-9]+)", text)
    if not match:
        raise ValueError(f"missing {prop}")
    return int(match.group(1), 0)


def main() -> int:
    failures = []
    for directory, source, output, dtsi_no, pcb, model in TARGETS:
        source_path = ROOT / "arch/arm64/boot/dts" / directory / f"{source}.dts"
        output_path = OUT / directory / f"{output}.dtbo"
        try:
            if not source_path.is_file():
                raise ValueError(f"missing source {source_path.relative_to(ROOT)}")
            if not output_path.is_file() or output_path.stat().st_size == 0:
                raise ValueError(f"missing/empty output {output_path.relative_to(ROOT)}")
            source_text = source_path.read_text()
            decompiled = subprocess.run(
                ["dtc", "-I", "dtb", "-O", "dts", str(output_path)],
                check=True, capture_output=True, text=True,
            ).stdout
            strings = subprocess.run(
                ["strings", str(output_path)], check=True, capture_output=True, text=True
            ).stdout
            if "qcom,sm8150-mtp" not in strings:
                raise ValueError("compiled DTBO string table lacks SM8150 MTP compatible")
            if scalar(decompiled, "oplus,dtsi_no") != dtsi_no:
                raise ValueError("compiled oplus,dtsi_no does not match expected project")
            pcb_match = re.search(
                r"\\boplus,pcb_range\\s*=\\s*<\\s*(0x[0-9a-fA-F]+|[0-9]+)\\s+(0x[0-9a-fA-F]+|[0-9]+)",
                decompiled,
            )
            if not pcb_match:
                raise ValueError("missing or unparseable oplus,pcb_range property")
            actual_pcb = tuple(int(value, 0) for value in pcb_match.groups())
            if actual_pcb != pcb:
                raise ValueError(f"compiled PCB range {actual_pcb} != expected {pcb}")
            if model not in decompiled:
                raise ValueError(f"compiled model does not identify {model}")
            if 'compatible = "qcom,sm8150-mtp"' not in source_text:
                raise ValueError("source compatible declaration missing")
            print(f"PASS {output_path.relative_to(ROOT)}: dtsi={dtsi_no}, pcb={pcb}")
        except Exception as exc:  # report every failing target in one CI run
            failures.append(f"FAIL {directory}/{output}.dtbo: {exc}")

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print(f"Validated metadata for {len(TARGETS)} OP7-series DTBO artifacts.")
    print("This does not prove stock equivalence or hardware compatibility.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
