### AnyKernel3 Ramdisk Mod Script
## Delta Kernel - OnePlus 7 (guacamoleb)

properties() { '
kernel.string=Delta Kernel | LineageOS 24.0 | OnePlus 7
do.devicecheck=0
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanuponabort=0
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; }

BLOCK=auto;
IS_SLOT_DEVICE=auto;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

. tools/ak3-core.sh;

dump_boot;
write_boot;
