# Delta Kernel — OnePlus 7 Series Bring-up

## Scope

Target the standard (non-5G) OnePlus 7, 7 Pro, 7T and 7T Pro on the existing SM8150 kernel source. Preserve the known-working OnePlus 7T baseline (`hotdogb`) and the branch's existing BakaSU + SUSFS integration.

## Correct device map

- OnePlus 7: `guacamoleb`
- OnePlus 7 Pro: `guacamole`
- OnePlus 7T: `hotdogb`
- OnePlus 7T Pro: `hotdog`

Do not swap the `hotdog` and `hotdogb` identities.

## Work completed in this branch

- Enabled the existing `guacamoleb-overlay-t0.dts` source in the `18857` DT overlay Makefile.
- Enabled existing `sm8150-mtp-overlay.dts` source files in the `18865`, `19801` and `19863` DT overlay Makefiles.
- Preserved the existing overlay base-DTB associations.
- Did not change the shared SM8150 defconfig, device DTSI content, BakaSU, SUSFS, or the existing hotdogb runtime implementation.

## Next gates

1. CI compile of all four overlay source areas.
2. Compare generated DTBOs with stock device firmware and confirm the matching board/revision IDs.
3. Verify DTBO packaging and selection by the target ROM/bootloader.
4. Verify per-device panel, touch, fingerprint, camera, charging, NFC, audio, thermal and power behavior.
5. Produce per-device flash ZIPs only after device checks and boot validation are complete.

Compilation is a source/build milestone, not a support claim.
