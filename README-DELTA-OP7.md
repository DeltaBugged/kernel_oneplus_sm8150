# Delta Kernel — OnePlus 7 Series

Delta Kernel is being expanded from the existing OnePlus 7T (hotdogb) baseline to the standard OnePlus 7 family.

## Device matrix

| Device | Codename | Vendor source area(s) | Current status |
|---|---|---|---|
| OnePlus 7 | guacamoleb | 18857 | Overlay targets compile; stock comparison and device validation pending |
| OnePlus 7 Pro | guacamole | 18865, 19801, 19863 | Overlay targets compile; stock comparison and device validation pending |
| OnePlus 7T | hotdogb | 18865, 19863 | Existing baseline; regression target |
| OnePlus 7T Pro | hotdog | 19801 | Overlay targets compile; stock comparison and device validation pending |

**Codename reminder:** hotdogb is OnePlus 7T; hotdog is OnePlus 7T Pro. The 5G variants are intentionally out of scope.

## Source baseline

- Kernel: Linux 4.14.357-openela
- SoC family: Qualcomm SM8150
- Starting branch: derpfest-17-base
- Shared baseline defconfig: arch/arm64/configs/vendor/sm8150-perf_defconfig
- Root implementation: **BakaSU + SUSFS** (existing branch integration)

## Root implementation policy

Preserve the existing BakaSU source, hooks, configuration, and SUSFS integration while bringing up additional devices. Do not replace the root implementation as part of this device expansion. Any required root-specific changes must be isolated, justified by a build/runtime failure, and tested separately.

## Bring-up rules

1. Keep the existing hotdogb build as the known-good regression target.
2. Do not assume that a shared SoC means identical board configuration.
3. Verify each device's DTS/DTBO, panel, touch, fingerprint, camera and power configuration against its stock or known-working device tree.
4. Keep per-device defconfig fragments where hardware requires them; do not clone the whole kernel configuration unnecessarily.
5. Produce separate flash packages only after each device has a verified boot image and correct AnyKernel3 device checks.
6. Never publish a device as supported based on compilation alone. Require boot and hardware validation.

## Current implementation phase

The vendor overlay sources are wired into the DTBO build and the 13 expected overlay artifacts have compiled successfully in GitHub Actions. Stock DTBO equivalence, board/revision selection, target-ROM packaging, and physical-device validation are still pending.

See DELTA-OP7-DTS-AUDIT.md for the source include-chain findings and DELTA-OP7-BRINGUP.md for the implementation gates.
