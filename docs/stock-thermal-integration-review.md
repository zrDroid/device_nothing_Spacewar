# Spacewar stock thermal integration: unresolved release blocker

Review basis: `7b5f4f8ab744bbac24033e50dc5f0579c2d048c9` (zrDroid lineage-24.0).
Donor: Nothing OS Spacewar V3.2-260416-1140, exact logical partition images.

This review is not an activation patch. Do not merge or build the thermal HAL integration as ready until the sensor-failure path is resolved. No production settings, thermal thresholds, kernel, firmware, SELinux, or init files are changed by this document.

## Exact stock payload inventory

| Path | SHA-256 |
| --- | --- |
| `system_ext/bin/sltntc` | `59c95e0643ac4e04510ebc5cfc9ad1c27dbf766c50fe9ef248c113eb122f0af3` |
| `system_ext/etc/init/sltntc.rc` | `4d7ecdb17bc12dc09ccde67bf45608bf4ce3483897aee7625fbe0ea58c0beb43` |
| `system_ext/etc/sltntc/sltntc.conf` | `969d11d15b15b62e0e488b1e55da1031311e7dc918ee7bb5caaac9525a906416` |
| `system_ext/etc/sltntc/sltntc_SM7325.conf` | `18a833a9088dc13436dd4c9d43380f245cd6b931c135465897c2f140e568bdce` |
| `vendor/bin/hw/android.hardware.thermal@2.0-service.qti` | `c05280c46b003f21aaec2faa49ae907811fe36bd0181f0ed2e5efbb99d150475` |
| `vendor/etc/init/android.hardware.thermal@2.0-service.qti.rc` | `a209377409d9441badcfd50a2631eb79f2f81a81848be66b1100ee5330182091` |
| `vendor/etc/vintf/manifest/android.hardware.thermal@2.0-service.qti.xml` | `963119de0310765a376a61ec01854f70c6daa91bff75f0d6eaedc6e4b7f2a8b3` |

Use native Python extract-utils syntax (no legacy leading `-` for ELF binaries), native generated binary/init/config/XML modules and the donor's original bytes. Preserve existing thermal-engine and all thermal configuration files. There is no competing installed native HAL to remove.

## Native lifecycle and access

The donor HIDL HAL registers versions 1.0 and 2.0, runs root/root in class hal, restarts after the ADSP boot gate, and supports the existing property-controlled threshold mechanism. Do not supply new threshold values. The separate sltntc service is disabled until sys.boot_completed=1 and persist.sys.sltntc.enable=1, runs as system with system/readproc/root groups, and produces calibrated Nothing shell-temperature estimates. Preserve the two original configuration files. The native default is persist.sys.sltntc.enable=1.

The donor CIL labels /proc/shell-temp as proc_simulated_temp and grants sltntc open/write only; its executable has sltntc_exec and its Binder registration uses sltntc_service. Only the exact stock HAL executable needs the hal_thermal_default_exec label. The active qcom generic policy already supplies thermal sysfs and SoC-info read access. Stock sltntc specifically has vendor_sysfs_usb_supply directory search and file read/open; no generic sysfs write grant is needed. A system_ext daemon domain and exact proc/service labels should follow the existing split system/vendor policy. Do not grant unrelated Binder clients or add a speculative health HAL client role: the exact binary has legacy health/HIDL DT_NEEDED libraries but no directly imported IHealth symbols.

The native binary group root permits a root:root 0660 /proc/shell-temp endpoint. A planned kernel-side validity flag must reject uninitialized samples. A reviewed explicit invalidation operation can clear samples when the native service is stopped or restarting; it must not fabricate replacement readings. A running process is not evidence that real samples are ready. No arbitrary thermal thresholds or freshness times are introduced.

## Blocking finding: stock HAL fabricates a 25 C reading on missing input

Static AArch64 disassembly of the exact donor HAL gives the global initializer at 0xb630. It sets sensor type 3 (SKIN), name `test sensor` (0x7dd9), value 0x41c80000 = 25.0 C and severity NONE at 0xb650–0xb6a8. The HIDL v2 get-current-temperatures function checks the vector count at 0x1c5a8. On an empty result, it inserts this singleton dummy for an unfiltered or matching SKIN request (0x1c5e0–0x1c6a8), and logs `Returning Dummy Temperature Value` (0x1c9ac). Other empty typed queries return failure. An additional legacy fallback logs `Returning Dummy Value`. Runtime read failures return failure rather than a new genuine sample. Thus simply rejecting invalid kernel samples does not prevent the HAL from publishing a fabricated skin value. No asynchronous callback dummy emission was established; synchronous calls are sufficient to matter.

[LOS 24 ThermalManagerService](https://github.com/LineageOS/android_frameworks_base/blob/lineage-24.0/services/core/java/com/android/server/power/thermal/ThermalManagerService.java#L1891-L1918) accepts successful HIDL temperatures, including this name/value. Its [headroom watcher](https://github.com/LineageOS/android_frameworks_base/blob/lineage-24.0/services/core/java/com/android/server/power/thermal/ThermalManagerService.java#L2184-L2210) explicitly polls SKIN temperatures and samples them. The initial cache accepts returned values too. Merely seeing HAL Ready true is insufficient.

## Acceptance and next decision

A readiness helper or init property only detects startup or process lifecycle; it cannot reliably prevent the exact binary's dummy fallback during a transient read failure. Removing the fallback in a targeted exact-SHA-gated native implementation, if separately authorized, is a distinct correction. No blob or framework has been changed here. The kernel's original protection and stock thermal engine must remain active. The valid sample cadence and hung-producer stale-cache behavior need real device evidence before release; do not infer a timeout from an arbitrary number.

Review and test genuine CPU, battery, SoC, USB, and shell sensor values, SKIN filtered and unfiltered queries, invalid and missing sensor behavior, boot before the producer's first valid sample, producer crash/restart, stale-cache behavior, offline charging, and stock protective thresholds. Reject `test sensor`, dummy values or synthetic substitutes. Confirm SELinux enforcing without broad grants and HIDL service registration. No ROM build or device tests were conducted for this review.
