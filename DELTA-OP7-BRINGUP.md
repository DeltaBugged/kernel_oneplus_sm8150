# Delta Kernel — OnePlus 7 Series Bring-up

## Scope

Target the standard (non-5G) OnePlus 7, 7 Pro, 7T and 7T Pro on the existing SM8150 kernel source. Preserve the known-working OnePlus 7T baseline (hotdogb) and the branch's existing BakaSU + SUSFS integration.

## Correct device map

- OnePlus 7: guacamoleb — source area 18857
- OnePlus 7 Pro: guacamole — source areas 18865, 19801, 19863
- OnePlus 7T: hotdogb — source areas 18865, 19863
- OnePlus 7T Pro: hotdog — source area 19801

Do not swap the hotdog and hotdogb identities. 5G variants are out of scope.

## Work completed in this branch

- Enabled the existing guacamoleb-overlay-t0.dts source in the 18857 DT overlay Makefile.
- Enabled existing sm8150-mtp-overlay.dts source files in the 18857, 18865, 19801 and 19863 DT overlay Makefiles.
- Preserved existing base-DTB associations and device DTSI contents.
- Added CI source-audit and DT overlay compilation workflows.
- CI successfully compiled and uploaded 13 DTBO artifacts.
- Did not change the shared SM8150 defconfig, root implementation, or existing hotdogb runtime implementation.

## Next gates

1. Compare generated overlays with exact stock device firmware and confirm board / PCB revision matching.
2. Establish the target ROM's DTB/DTBO packaging and bootloader selection path.
3. Verify per-device panel, touch, fingerprint, camera, charging, NFC, audio, thermal and power behavior.
4. Build device-specific kernel images and flash packages with strict device checks only after the image/DTB path is proven.
5. Boot-test each physical device. A source or CI compile is not a device-support claim.

Do not flash generated DTBOs on a phone until stock matching and selection have been verified.
