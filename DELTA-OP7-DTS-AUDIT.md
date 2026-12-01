# Delta Kernel — OnePlus 7 Series DTS Audit

Branch: delta-op7-series

## Verified device identity

| Device | Codename |
|---|---|
| OnePlus 7 | guacamoleb |
| OnePlus 7 Pro | guacamole |
| OnePlus 7T | hotdog |
| OnePlus 7T Pro | hotdogb |

This distinction matters: hotdogb is the OnePlus 7T and hotdog is the OnePlus 7T Pro. The 5G models are excluded.

## Source include-chain inventory

The kernel DTS Makefile includes the four vendor source areas below. The OnePlus MTP overlay entry points select different device-specific DTSI chains within those areas.

| Source area | Overlay entry point | Device chain | Device |
|---|---|---|---|
| 18857 | sm8150-mtp-overlay.dts, guacamoleb-overlay-t0.dts | guacamoleb_sm8150.dtsi, guacamoleb.dtsi, guacamoleb_t0.dtsi | OnePlus 7 |
| 18865 | sm8150-mtp-overlay.dts | guacamole.dtsi, guacamole_sm8150.dtsi, guacamole_t0.dtsi | OnePlus 7 Pro |
| 18865 | sm8150-mtp-overlay-t0.dts, sm8150-mtp-overlay-evt-pvt-dvt.dts, sm8150-mtp-overlay-evt-pvt-dvt-second.dts | hotdogb_sm8150.dtsi, hotdogb.dtsi, hotdogb_t0.dtsi / hotdogb_pvt.dtsi / hotdogb_pvt_second.dtsi | OnePlus 7T |
| 19801 | sm8150-mtp-overlay.dts | guacamole.dtsi, guacamole_sm8150.dtsi, guacamole_t0.dtsi | OnePlus 7 Pro |
| 19801 | sm8150-mtp-overlay-t0.dts, sm8150-mtp-overlay-evt-pvt-dvt.dts | hotdog.dtsi, hotdog_sm8150.dtsi, hotdog_t0.dtsi / hotdog_dvt.dtsi | OnePlus 7T Pro |
| 19863 | sm8150-mtp-overlay.dts | guacamole.dtsi, guacamole_sm8150.dtsi, guacamole_t0.dtsi | OnePlus 7 Pro |
| 19863 | sm8150-mtp-overlay-t0.dts, sm8150-mtp-overlay-evt-pvt-dvt.dts, sm8150-mtp-overlay-evt-pvt-dvt-second.dts | hotdogb_sm8150.dtsi, hotdogb.dtsi, hotdogb_t0.dtsi / hotdogb_pvt.dtsi / hotdogb_pvt_second.dtsi | OnePlus 7T |

The overlay files declare Qualcomm SM8150 MTP compatibility and carry OPlus DTSI-number / PCB-range metadata. Those values must be matched to the exact stock firmware board and revision before any overlay is flashed. A matching include chain and successful compile do not prove bootloader selection or hardware compatibility.

## Build-system changes

The existing overlay sources are now included as DTBO targets in their vendor Makefiles:

- 18857: added guacamoleb-overlay-t0.dtbo and sm8150-mtp-overlay.dtbo
- 18865: added sm8150-mtp-overlay.dtbo; existing T0 and EVT/PVT/DVT targets retained
- 19801: added sm8150-mtp-overlay.dtbo; existing T0 and EVT/PVT/DVT targets retained
- 19863: added sm8150-mtp-overlay.dtbo; existing T0 and EVT/PVT/DVT targets retained

The existing base-DTB associations were retained. No device DTSI contents, shared defconfig, root implementation, or working hotdogb runtime code were changed in this source-wiring step.

## CI result

GitHub Actions DT overlay build completed successfully and verified 13 non-empty DTBO artifacts across 18857, 18865, 19801, and 19863.

https://github.com/DeltaBugged/kernel_oneplus_sm8150/actions/runs/46570668756

## Remaining engineering work

1. Obtain the exact stock DTBO images / firmware builds for each supported model and hardware revision.
2. Compare generated overlay metadata, compatible strings, board IDs, OPlus DTSI numbers, PCB ranges, and applied node changes against stock.
3. Confirm which overlay combinations the target ROM and bootloader actually select; do not flash source-built overlays until this is established.
4. Verify panel, touch, fingerprint, camera, PMIC, GPIO, NFC, charging, audio, thermal and power nodes against device-specific stock DTS.
5. Build device-specific kernel images and AnyKernel3 packages only after the boot-image / DTB selection path is known. Keep strict codename checks in each package.
6. Boot-test each physical device and validate major hardware. Keep hotdogb as the regression baseline.

## Validation status

- Device codename mapping: verified against LineageOS device listings.
- DTS include-chain inventory: inspected for the listed overlay entry points.
- Overlay Makefile wiring: complete.
- DTBO compilation: passed for 13 artifacts in CI.
- Stock DTBO equivalence and board/revision matching: pending.
- ROM / bootloader DTBO selection: pending.
- Physical boot and hardware validation: pending.

**Do not treat the branch or any generated artifact as universal-device support until the pending checks pass.**
