# Delta Kernel — OnePlus 7 Series DTS Audit

Branch: `delta-op7-series`

## Device identity (verified against the source include chains)

| Device | Codename | Vendor DTS source area |
|---|---|---|
| OnePlus 7 | `guacamoleb` | `18857` |
| OnePlus 7 Pro | `guacamole` | `18865`, `19801`, `19863` |
| OnePlus 7T | `hotdogb` | `18865`, `19863` |
| OnePlus 7T Pro | `hotdog` | `19801` |

This mapping is important: **hotdogb is the OnePlus 7T; hotdog is the OnePlus 7T Pro.** The existing README matrix uses this mapping.

## Confirmed source layout

The kernel's `arch/arm64/boot/dts/Makefile` includes the vendor directories used by the OnePlus sources:

- `18857`
- `18865`
- `19801`
- `19863`

Device-specific overlay entry points and their include chains found in the repository:

| Device | Overlay source | Device include chain |
|---|---|---|
| OnePlus 7 | `18857/guacamoleb-overlay-t0.dts` and `18857/sm8150-mtp-overlay.dts` | `guacamoleb_sm8150.dtsi`, `guacamoleb.dtsi`, `guacamoleb_t0.dtsi` |
| OnePlus 7 Pro | `sm8150-mtp-overlay.dts` in `18865`, `19801`, `19863` | `guacamole.dtsi`, `guacamole_sm8150.dtsi`, `guacamole_t0.dtsi` |
| OnePlus 7T | `sm8150-mtp-overlay-t0.dts` and EVT/PVT/DVT variants in `18865` and `19863` | `hotdogb_sm8150.dtsi`, `hotdogb.dtsi`, revision-specific include |
| OnePlus 7T Pro | `sm8150-mtp-overlay-t0.dts` and EVT/PVT/DVT source in `19801` | `hotdog.dtsi`, `hotdog_sm8150.dtsi`, revision-specific include |

The overlay entry points use the shared SM8150 MTP base and have the Qualcomm SM8150 MTP compatible string. They are vendor DT overlays, not proof of a complete device boot configuration by themselves.

## Build-system changes made

The per-directory Makefiles previously omitted existing overlay source files. The following existing sources are now listed as DTBO targets:

- `18857`: added `guacamoleb-overlay-t0.dtbo`
- `18865`: added `sm8150-mtp-overlay.dtbo`
- `19801`: added `sm8150-mtp-overlay.dtbo`
- `19863`: added `sm8150-mtp-overlay.dtbo`

The existing base-DTB associations were retained and applied to these added overlays. No device DTSI contents, shared defconfig, root implementation, or working hotdogb runtime code were changed in this step.

## Remaining engineering work

1. Compile all four overlay areas and inspect the resulting DTBO artifacts.
2. Compare each overlay against the exact stock/known-working vendor DTBO for its hardware revision.
3. Verify panel, touch, fingerprint, camera, PMIC, GPIO, NFC, thermal and power nodes.
4. Audit the ROM's DTB/DTBO packaging and bootloader selection path; confirm these built overlays are actually selected on each device.
5. Only then create per-device AnyKernel3 packages with strict device checks.
6. Boot-test each device and validate all major hardware. Keep hotdogb as the regression baseline.

## Validation status

- Source include-chain inventory: completed for the files listed above.
- Missing existing overlay Makefile entries: added.
- DTBO compilation on CI: pending.
- Stock overlay equivalence and bootloader selection: pending.
- Hardware boot validation: pending.

**Do not treat the branch or any generated artifact as universal-device support until the pending checks pass.**
