# Delta Kernel — OnePlus 7 Series

Delta Kernel is being expanded from the existing OnePlus 7T (hotdogb) base to the standard OnePlus 7 family.

## Initial target matrix

| Device | Codename | Status |
|---|---|---|
| OnePlus 7 | guacamoleb | Bring-up pending |
| OnePlus 7 Pro | guacamole | Bring-up pending |
| OnePlus 7T | hotdogb | Existing baseline; regression target |
| OnePlus 7T Pro | hotdog | Bring-up pending |

5G variants are intentionally out of scope for this series.

## Source baseline

- Kernel: Linux 4.14.357-openela
- SoC family: Qualcomm SM8150
- Starting branch: `derpfest-17-base`
- Shared baseline defconfig: `arch/arm64/configs/vendor/sm8150-perf_defconfig`
- Root implementation: **BakaSU** (existing integration)

## Root implementation policy

BakaSU is the root solution in this kernel. Do not replace it with KernelSU, KernelSU-Next, or another root implementation as part of this device expansion. Preserve the existing BakaSU source, hooks, configuration, and working behavior unchanged while bringing up additional devices. Any required BakaSU-specific changes must be isolated, justified by a build/runtime failure, and tested separately.

## Bring-up rules

1. Keep the existing hotdogb build as the known-good regression target.
2. Preserve BakaSU; this project is not a KernelSU port.
3. Do not assume that a shared SoC means identical board configuration.
4. Verify each device's DTS/DTBO, panel, touch, fingerprint, camera and power configuration against its stock or known-working device tree.
5. Keep per-device defconfig fragments where hardware requires them; do not clone the whole kernel configuration unnecessarily.
6. Produce separate flash packages only after each device has a verified boot image and correct AnyKernel3 device checks.
7. Never publish a device as supported based on compilation alone. Require boot and hardware validation.

## Current phase

Repository inventory and device-tree/configuration audit. This branch is a development scaffold, not a claim that all four devices already boot.
