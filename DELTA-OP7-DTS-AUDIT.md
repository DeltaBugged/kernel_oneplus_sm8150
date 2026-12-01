# Delta Kernel — OnePlus 7 Series DTS Audit

Branch audited: `delta-op7-series`
Base commit audited: `724b1c262dea77322976cf19bb080aaca085cbe9`

## Scope

This is a source-tree inventory only. It does not claim that any additional device boots, and it does not change the existing hotdogb build.

## Confirmed source layout

The kernel's `arch/arm64/boot/dts/Makefile` includes all five vendor directories:

- `18821`
- `18857`
- `18865`
- `19801`
- `19863`

The following OnePlus-family device include files are present in the source tree:

| Directory | Device DTSI files found |
|---|---|
| `18857` | `guacamole.dtsi`, `guacamoleb.dtsi`, `guacamoleb_sm8150.dtsi`, `guacamoleb_t0.dtsi`, `guacamole_sm8150.dtsi`, `guacamole_t0.dtsi` |
| `18865` | `guacamole.dtsi`, `hotdogb.dtsi`, `hotdogb_sm8150.dtsi`, `hotdogb_t0.dtsi`, `guacamole_sm8150.dtsi`, `guacamole_t0.dtsi` |
| `19801` | `guacamole.dtsi`, `hotdog.dtsi`, `hotdog_sm8150.dtsi`, `hotdog_t0.dtsi`, `guacamole_sm8150.dtsi`, `guacamole_t0.dtsi` |
| `19863` | `guacamole.dtsi`, `hotdogb.dtsi`, `hotdogb_sm8150.dtsi`, `hotdogb_t0.dtsi`, `guacamole_sm8150.dtsi`, `guacamole_t0.dtsi` |

Additional camera include files are present for guacamoleb, hotdog, and hotdogb variants. The guacamoleb overlay source `18857/guacamoleb-overlay-t0.dts` is also present.

## Important build-system finding

The per-directory Makefiles inspected in `18857`, `18865`, `19801`, and `19863` list generic SM8150 MTP DTB/DTBO targets. They do not list device-named guacamole/hotdog DTB or DTBO targets.

The device-specific files found above are primarily `.dtsi` include fragments, not standalone device entry-point `.dts` files. Therefore, their presence alone does not establish that the correct device tree is compiled or packaged.

## Next required work

1. Trace the exact stock/known-working device-tree entry points and their include chains for each codename.
2. Compare panel, touch, fingerprint, camera, PMIC, GPIO, NFC, and power nodes per device.
3. Identify which DTB/DTBO artifacts the current DerpFest 17 build actually packages for the hotdogb baseline.
4. Add only verified device entry points and build targets; do not repurpose generic MTP targets.
5. Keep the current baseline configuration and its known-good output unchanged until a separate build validates.

## Validation status

- Source inventory: complete for the directories listed above.
- Device-specific DTS entry-point and include-chain audit: pending.
- DTB/DTBO build and packaging audit: pending.
- Hardware boot validation: pending for additional devices.
