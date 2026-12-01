#!/usr/bin/env python3
"""Source-level display/touch audit for the standard OnePlus 7-series DTS trees.

This validates checked-in wiring and declarations only; it does not prove that
a panel, touch IC, firmware, or GPIO works on physical hardware.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]

def read(path: str) -> str:
    p = ROOT / path
    if not p.is_file():
        raise AssertionError(f"missing required source: {path}")
    return p.read_text(errors="replace")

def require(text: str, pattern: str, where: str) -> None:
    if not re.search(pattern, text, re.M | re.S):
        raise AssertionError(f"{where}: missing {pattern!r}")

def main() -> int:
    checks = []

    # The real kernel build merges this vendor fragment with the shared
    # defconfig. Keep the common defconfig untouched for the known-good 7T.
    oplus = read("arch/arm64/configs/vendor/oplus.config")
    for option in (
        "CONFIG_TOUCHPANEL_OPLUS=y",
        "CONFIG_TOUCHPANEL_SYNAPTICS=y",
        "CONFIG_TOUCHPANEL_SYNAPTICS_S3706=y",
        "CONFIG_TOUCHPANEL_SAMSUNG=y",
        "CONFIG_TOUCHPANEL_SAMSUNG_S6SY761=y",
    ):
        require(oplus, rf"^{re.escape(option)}$", "vendor/oplus.config")
    require(oplus, r"^# CONFIG_TOUCHSCREEN_ST is not set$", "vendor/oplus.config")
    require(oplus, r"^# CONFIG_TOUCHSCREEN_SYNAPTICS_TCM is not set$", "vendor/oplus.config")
    checks.append("vendor touch-panel config enables OPlus Synaptics S3706 and Samsung S6SY761")

    # Verify the Kconfig/Makefile path actually builds the selected drivers.
    top_make = read("drivers/input/touchscreen/Makefile")
    op_make = read("drivers/input/touchscreen/oplus_touchscreen/Makefile")
    syn_make = read("drivers/input/touchscreen/oplus_touchscreen/Synaptics/Makefile")
    s3706_make = read("drivers/input/touchscreen/oplus_touchscreen/Synaptics/S3706/Makefile")
    s3706_kconfig = read("drivers/input/touchscreen/oplus_touchscreen/Synaptics/S3706/Kconfig")
    samsung_make = read("drivers/input/touchscreen/oplus_touchscreen/Samsung/Makefile")
    samsung_s6_make = read("drivers/input/touchscreen/oplus_touchscreen/Samsung/S6SY761/Makefile")
    samsung_s6_kconfig = read("drivers/input/touchscreen/oplus_touchscreen/Samsung/S6SY761/Kconfig")
    require(top_make, r"obj-\$\(CONFIG_TOUCHPANEL_OPLUS\)\s+\+= oplus_touchscreen/", "touchscreen Makefile")
    require(op_make, r"obj-\$\(CONFIG_TOUCHPANEL_SYNAPTICS\)\s+\+= Synaptics/", "OPlus touchscreen Makefile")
    require(syn_make, r"obj-\$\(CONFIG_TOUCHPANEL_SYNAPTICS_S3706\)\s+\+= S3706/", "Synaptics Makefile")
    require(s3706_make, r"obj-\$\(CONFIG_TOUCHPANEL_SYNAPTICS_S3706\)\s+\+= synaptics_drivers_s3706\.o", "S3706 Makefile")
    require(s3706_kconfig, r"config TOUCHPANEL_SYNAPTICS_S3706", "S3706 Kconfig")
    require(samsung_make, r"obj-\$\(CONFIG_TOUCHPANEL_SAMSUNG_S6SY761\)\s+\+= S6SY761/", "Samsung touchscreen Makefile")
    require(samsung_s6_make, r"obj-\$\(CONFIG_TOUCHPANEL_SAMSUNG_S6SY761\)\s+\+= sec_drivers_s6sy761\.o", "Samsung S6SY761 Makefile")
    require(samsung_s6_kconfig, r"config TOUCHPANEL_SAMSUNG_S6SY761", "Samsung S6SY761 Kconfig")
    checks.append("Synaptics S3706 and Samsung S6SY761 Kconfig/Makefile build chains are connected")

    # The touch nodes live in each project's sm8150-oem.dtsi, not the
    # generic sm8150-mtp.dtsi. Projects 18857, 18865 and 19863 use S3706.
    for project, path in (
        (18857, "arch/arm64/boot/dts/18857/sm8150-oem.dtsi"),
        (18865, "arch/arm64/boot/dts/18865/sm8150-oem.dtsi"),
        (19863, "arch/arm64/boot/dts/19863/sm8150-oem.dtsi"),
    ):
        src = read(path)
        require(src, r'compatible\s*=\s*"synaptics-s3706"', path)
        require(src, rf"project_id\s*=\s*<{project}>", path)
        require(src, r"touchpanel,display-coords\s*=\s*<\d+\s+\d+>", path)
        require(src, r"irq-gpio\s*=\s*<&tlmm\s+\d+", path)
        require(src, r"reset-gpio\s*=\s*<&tlmm\s+\d+", path)
        checks.append(f"{project}: S3706 node, project ID, display geometry and GPIO declarations present")

    # Project 19801 uses the Samsung S6SY761 touch controller.
    p19801 = read("arch/arm64/boot/dts/19801/sm8150-oem.dtsi")
    require(p19801, r'compatible\s*=\s*"sec-s6sy761"', "19801 touch node")
    require(p19801, r'chip-name\s*=\s*"S6SY761"', "19801 touch node")
    require(p19801, r"project_id\s*=\s*<19801>", "19801 touch node")
    checks.append("19801: Samsung S6SY761 node and project ID present")

    # Each vendor area declares the same supported DSI display candidates;
    # selection still depends on actual panel/boot firmware and is not inferred.
    panel_lists = []
    for project in (18857, 18865, 19801, 19863):
        src = read(f"arch/arm64/boot/dts/{project}/sm8150-oem.dtsi")
        match = re.search(r"qcom,dsi-display-list\s*=\s*(.*?);", src, re.S)
        if not match:
            raise AssertionError(f"{project}: missing qcom,dsi-display-list")
        panel_lists.append(set(re.findall(r"&([A-Za-z0-9_]+)", match.group(1))))
    if not all(p == panel_lists[0] for p in panel_lists[1:]):
        raise AssertionError("vendor areas have different DSI panel candidate lists")
    checks.append(f"DSI panel candidate list consistent across 18857/18865/19801/19863 ({len(panel_lists[0])} entries)")

    for item in checks:
        print("PASS " + item)
    print(f"Validated {len(checks)} display/touch source checks.")
    print("Source validation is not physical panel/touch compatibility certification.")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise SystemExit(1)
