### AnyKernel3 Ramdisk Mod Script
## osm0sis @ xda-developers

properties() { '
kernel.string=KernelSU-Next A17 for Zenfone Max Pro M1 (X00TD)
do.devicecheck=1
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanuponabort=0
device.name1=X00TD
device.name2=ASUS_X00T_2
device.name3=ASUS_X00TD
device.name4=
device.name5=
supported.versions=
supported.patchlevels=
'; }

BLOCK=/dev/block/mmcblk0p12;
IS_SLOT_DEVICE=0;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

. tools/ak3-core.sh;

dump_boot;
write_boot;
