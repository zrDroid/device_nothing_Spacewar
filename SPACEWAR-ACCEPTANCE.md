# Spacewar — foundation and compact device acceptance

## Source contract (2026-12-28)

| Project | Audited starting commit / branch |
|---|---|
| ROM manifest | crdroidandroid/android `17.0` ab72818a7c912dd20451d3331070999014eec691 (Android 17 r1) |
| Device | LineageOS/android_device_nothing_Spacewar `lineage-24.0` 02595ffcc113f6664f87772cdbeedc30c74267f2 |
| Kernel | LineageOS/android_kernel_nothing_sm7325 `lineage-24.0` f431f6e1365312ed0bdd1ab1a5575ce57b5532f6 + [kernel Draft #1](https://github.com/zrDroid/android_kernel_nothing_sm7325/pull/1) (exact three approved patch contents) |
| Vendor | TheMuppets/proprietary_vendor_nothing_Spacewar dfb1065b3bb43b9c9b00a7efde5e50b12a59ad24 |
| Camera (pending coordinated approval) | crdroidandroid/vendor_nothing_camera-Spacewar 41ac05aa3ad012679378a12e36aba1b0b14b269a + native fe648508 removal of NothingExperience; zrDroid branch 17.0-zrdroid |
| Hardware | LineageOS/android_hardware_nothing e8b1ac5e646e29cdcf486cd43a37d139c0acc49b |
| GApps | zrDroid/vendor_gapps cinnamonbun da02c67e837fc088b9e6d4c6095682cbe2fa18f1 |
| Shared vendor | zrDroid/android_vendor_crdroid 17.0 48ee7c84d0e363a46684dae6dd06d3e9b53131da (existing intentional debloat including STK) |
| Addons | Original crdroidandroid/android_vendor_addons 17.0 66876255a06dfc66c8f210f1e869514c6c9056b1, from ROM manifest |

These are audit references, not sync pins. Reuse earlier audit evidence; no original firmware mixing. Device/vendor/kernel/hardware are version-matched; the platform's QCOM CAF and platform HALs are already supplied by crDroid 17.0 manifest. `lineage.dependencies` remains as native LOS metadata; crDroid Roomservice reads `crdroid.dependencies` and must not introduce competing paths. The approved camera vendor product adds one explicit manifest project after its dependent reviews; no BCR or common device tree. Camera HAL remains LOS.

## Build handoff (not authorization)

- Copy the merged `local_manifests/Spacewar.xml` to the existing builder `/srv/local_manifests/Spacewar.xml`. It declares the four foundation repositories and the approved camera product; camera and vendor review dependencies must be merged before sync. Keep the existing shared `roomservice.xml` as the sole source of `vendor/gapps` and `vendor/lineage` overrides; do not repeat either project in a device manifest. Replace competing Spacewar declarations, not other device manifests.
- Existing docker-crdroid-cicd: `BRANCH_NAME=17.0`, `DEVICE_LIST=Spacewar` (case-sensitive), `WITH_GMS=true`, `OTA_URL` existing approved HTTPS JSON template with `{device}`. Existing signing keys, updater overlay, post-build publishing hooks and JSON format remain. Do not invent endpoint or publish/replace the current updater feed before successful OTA validation.
- Native product `lineage_Spacewar`. The existing [buildbot adapter](https://github.com/zrDroid/docker-crdroid-cicd/blob/master/src/build.sh#L311-L336) generates `vendor/partner_gms/products/gms.mk` only when `WITH_GMS=true`; shared `vendor/lineage/config/partner_gms.mk` then inherits `vendor/gapps/arm64/arm64-vendor.mk`. No direct device include: `WITH_GMS=false` must not bundle the zrDroid GApps. The builder removes its generated adapter during cleanup. Stock LineageSetupWizard and original crDroid `vendor/addons` remain; no old zr-addons clone.
- EROFS/LZ4 images for system/product/system_ext/vendor/vendor_dlkm/odm. The shared `rootdir/etc/fstab.default` enters vendor, vendor ramdisk and recovery; EROFS first, unchanged ext4 fallback and AVB flags. System postinstall type erofs, vendor remains erofs. Data, metadata, firmware mounts, AVB partition grouping, super geometry and recovery settings unchanged. Kernel's native EROFS/LZ4 supports basic compressed images; do not enable fragments/dedupe/newer incompatible flags. Inspect actual generated feature bits and effective build flags before flash.

## Checklist

- [x] Prior source audit: actual versions, dependency paths, exact 18 firmware hashes (modem LFS identity only), three justified kernel fixes, no additional tuning.
- [x] Static device diff: native six immutable filesystem settings, normal/recovery fstab, OTA postinstall, 360 dpi, corrected secondary `armv8-2a` variant (primary ARM64 unchanged), branch manifest and conditional shared GApps adapter ([Device #3](https://github.com/zrDroid/device_nothing_Spacewar/pull/3), merged `f6641a2`). This is not a successful build or boot claim.
- [ ] Authorized source sync: `repo manifest -r`, branch heads, actual LFS payloads and firmware SHA-256, no duplicate paths or unwanted Roomservice replacements, exact shared GApps/addons integration, verify one `vendor/gapps` and one `vendor/lineage` path, and sign/OTA configuration.
- [ ] Native Nothing Camera: resolve authorized camera/vendor branches, check all 14 input SHA-256 values, Soong module selection, no duplicate library/public-list destinations or aperture override. Practical camera tests (main/wide/front, photo/video/HFR, reopen, storage, permissions, Aperture, Night/MFNR/MFSR) remain open; see [camera review](camera/README.md).
- [ ] First build: effective kernel config (native thermal, WALT/EAS, PSI/MEMCG, LMKD, LRU, ZRAM, CFI/LTO), libion/sepolicy/HAL/VINTF, boot/recovery images, six EROFS images and feature bits, super capacity, payload postinstall metadata; no unsupported EROFS compression. For the requested flavor check the generated adapter and package selection; no accidental double GApps or OTA overlay. A vanilla build must not inherit the direct GApps makefile.
- [ ] First clean device boot after backup: encryption/F2FS, fingerprint enroll/unlock and HBM, NFC, camera, audio, USB, Glyph, actual 480 dp (1080 px at 360 dpi), setup and GApps. Verify SELinux enforcing; no global thermal or SELinux workaround.
- [ ] Offline charging, USB/PD/PPS charging, thermal behavior; suspend/resume and screen-off UDFPS, actual sleep residency and consumption; WLAN 5 GHz, roaming, hotspot, Bluetooth and audio routing. More than eight SoundTrigger open/close cycles; ZRAM reset lifecycle only in safe test environment; LMKD/PSI under real load.
- [ ] SIM voice/data, IMS registration, actual VoLTE/VoWiFi calls, SMS, network transitions and resume. Carrier or STK issue investigated only on demonstrated Spacewar-specific evidence.
- [ ] Recovery, both slots, clean OTA install, A/B postinstall and rollback, persistence and data access; backup before flash, no rollback promise across incompatible encryption/firmware. Publish OTA only after owner approves.

No build, sync, flash, migration, OTA publication or real hardware acceptance has been performed under this static review.
