#!/usr/bin/env python3
"""Source-level fingerprint/camera audit for OnePlus 7-series DTS variants.

Checks checked-in configuration, driver build wiring and device-tree include
selection. It does not prove sensor firmware, calibration or hardware operation.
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


def require(src: str, pattern: str, where: str) -> None:
    if not re.search(pattern, src, re.M | re.S):
        raise AssertionError(f"{where}: missing {pattern!r}")


def include(path: str, name: str) -> None:
    src = read(path)
    require(src, rf'^\s*#include\s+"{re.escape(name)}"\s*$', path)


def main() -> int:
    checks = []

    # Fingerprint: vendor config selects the Goodix capacitive driver. Optical
    # Goodix is deliberately not enabled; don't confuse it with this device.
    cfg = read("arch/arm64/configs/vendor/oplus.config")
    require(cfg, r"^CONFIG_OPLUS_FINGERPRINT=y$", "vendor/oplus.config")
    require(cfg, r"^CONFIG_OPLUS_FINGERPRINT_GKI_DISABLE=y$", "vendor/oplus.config")
    require(cfg, r"^CONFIG_OPLUS_FINGERPRINT_GOODIX=y$", "vendor/oplus.config")
    require(cfg, r"^# CONFIG_OPLUS_FINGERPRINT_GOODIX_OPTICAL is not set$", "vendor/oplus.config")
    input_kconfig = read("drivers/input/Kconfig")
    fp_kconfig = read("drivers/input/oplus_fp_drivers/Kconfig")
    fp_make = read("drivers/input/oplus_fp_drivers/Makefile")
    goodix_make = read("drivers/input/oplus_fp_drivers/goodix_optical_fp/Makefile")
    require(input_kconfig, r'source\s+"drivers/input/oplus_fp_drivers/Kconfig"', "drivers/input/Kconfig")
    require(fp_kconfig, r"menuconfig OPLUS_FINGERPRINT", "fingerprint Kconfig")
    require(fp_kconfig, r"config OPLUS_FINGERPRINT_GOODIX", "fingerprint Kconfig")
    require(fp_make, r'obj-\$\(CONFIG_OPLUS_FINGERPRINT\)\s*\+=\s*oplus_fp_common/', "fingerprint Makefile")
    require(fp_make, r'obj-y\s*\+=\s*goodix_optical_fp/', "fingerprint Makefile")
    require(goodix_make, r"gf_spi\.o", "Goodix optical Makefile")
    checks.append("Goodix capacitive fingerprint config and OPlus driver build wiring present")

    # Camera: shared SM8150 camera stack is enabled in the base defconfig and
    # the sensor-module Makefiles are connected to CONFIG_SPECTRA_CAMERA.
    base = read("arch/arm64/configs/vendor/sm8150-perf_defconfig")
    require(base, r"^CONFIG_SPECTRA_CAMERA=y$", "sm8150-perf_defconfig")
    cam_make = read("drivers/media/platform/msm/camera/Makefile")
    sensor_make = read("drivers/media/platform/msm/camera/cam_sensor_module/Makefile")
    require(cam_make, r"obj-\$\(CONFIG_SPECTRA_CAMERA\)\s*\+=\s*cam_sensor_module/", "camera Makefile")
    for subdir in ("cam_cci", "cam_csiphy", "cam_actuator", "cam_sensor", "cam_flash", "cam_eeprom", "cam_ois"):
        require(sensor_make, rf"obj-\$\(CONFIG_SPECTRA_CAMERA\)\s*\+=\s*{subdir}/", "camera sensor-module Makefile")
    checks.append("Spectra camera config and CCI/CSIPHY/sensor/actuator/flash/EEPROM/OIS build wiring present")

    # Device-specific overlay selections. These are the actual camera include
    # choices in the DTS entry points used for the four codenames.
    camera_selections = (
        ("OnePlus 7 / guacamoleb", "arch/arm64/boot/dts/18857/sm8150-mtp-overlay.dts", "sm8150-oem-camera-guacamoleb.dtsi"),
        ("OnePlus 7 Pro / guacamole", "arch/arm64/boot/dts/18865/sm8150-mtp-overlay.dts", "sm8150-oem-camera-t0.dtsi"),
        ("OnePlus 7T / hotdogb", "arch/arm64/boot/dts/18865/sm8150-mtp-overlay-t0.dts", "sm8150-oem-camera-hotdogb-t0.dtsi"),
        ("OnePlus 7T / hotdogb (later project)", "arch/arm64/boot/dts/19863/sm8150-mtp-overlay-t0.dts", "sm8150-oem-camera-hotdogb-t0.dtsi"),
        ("OnePlus 7T Pro / hotdog", "arch/arm64/boot/dts/19801/sm8150-mtp-overlay-t0.dts", "sm8150-oem-camera-hotdog-t0.dtsi"),
    )
    for label, overlay, camera in camera_selections:
        include(overlay, camera)
        require(read(f"arch/arm64/boot/dts/{overlay.split('/')[4]}/{camera}"), r"qcom,camera-flash", f"{label} camera DTS")
        checks.append(f"{label}: overlay selects {camera}")

    # Confirm the selected camera files contain sensor/CCI/EEPROM wiring,
    # not just a filename or a flash node.
    for camera in (
        "arch/arm64/boot/dts/18857/sm8150-oem-camera-guacamoleb.dtsi",
        "arch/arm64/boot/dts/18865/sm8150-oem-camera-t0.dtsi",
        "arch/arm64/boot/dts/18865/sm8150-oem-camera-hotdogb-t0.dtsi",
        "arch/arm64/boot/dts/19801/sm8150-oem-camera-hotdog-t0.dtsi",
        "arch/arm64/boot/dts/19863/sm8150-oem-camera-hotdogb-t0.dtsi",
    ):
        src = read(camera)
        require(src, r"&cam_cci0", camera)
        require(src, r"qcom,actuator", camera)
        require(src, r"qcom,eeprom", camera)
        require(src, r"qcom,camera-flash", camera)
    checks.append("Selected camera DTS files declare CCI, actuator, EEPROM and flash components")

    # Fingerprint/touch controller declarations are project-specific. 18857,
    # 18865 and 19863 use Synaptics S3706; 19801 uses Samsung S6SY761.
    for project in (18857, 18865, 19863):
        path = f"arch/arm64/boot/dts/{project}/sm8150-oem.dtsi"
        src = read(path)
        require(src, r'compatible\s*=\s*"synaptics-s3706"', path)
        require(src, rf"project_id\s*=\s*<{project}>", path)
        require(src, r"fingerprint_underscreen_support", path)
    p = "arch/arm64/boot/dts/19801/sm8150-oem.dtsi"
    src = read(p)
    require(src, r'compatible\s*=\s*"sec-s6sy761"', p)
    require(src, r"project_id\s*=\s*<19801>", p)
    require(src, r"fingerprint_underscreen_support", p)
    checks.append("All four project DTS trees declare their expected touch IC and under-display fingerprint support")

    for item in checks:
        print("PASS " + item)
    print(f"Validated {len(checks)} fingerprint/camera source checks.")
    print("This is source validation only; sensor operation and fingerprint enrollment require device testing.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise SystemExit(1)
