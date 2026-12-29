# Spacewar thermal telemetry (read-only profile)

This device change depends on the paired source change in
`zrDroid/android_hardware_qcom_thermal`, branch `lineage-24.0-legacy-um`.
Do not build or install this device change alone against the original HAL.
The Spacewar-only fork retains the native module name
`android.hardware.thermal-service.qti`. The generic upstream service has the
same module name, so syncing the wrong repository could silently select its
trip-writing behavior. Before building, verify the manifest resolves the
legacy-UM path to the Spacewar fork and its merged read-only implementation.

## Buildbot local manifest

Apply these two entries inside the existing local manifest (roomservice.xml).
The device repository does not supply or automatically apply a local manifest.

```xml
<remove-project name="LineageOS/android_hardware_qcom_thermal" path="hardware/qcom-caf/thermal-legacy-um" />
<project name="zrDroid/android_hardware_qcom_thermal" path="hardware/qcom-caf/thermal-legacy-um" remote="github" groups="qcom,lanai-vendor" revision="lineage-24.0-legacy-um" />
```

This replaces only the legacy-UM project from crDroid's `snippets/lineage.xml`;
the separate `hardware/qcom-caf/thermal` project is unchanged. The `github`
remote already exists in crDroid's `default.xml`. No commit pin is required.

`BOARD_USES_QCOM_HARDWARE := true` and `TARGET_BOARD_PLATFORM := lahaina`
select `hardware/qcom-caf/common/BoardConfigQcom.mk` through
`vendor/lineage/config/BoardConfigLineage.mk`. The common Qualcomm configuration
includes lahaina in `LEGACY_UM_PLATFORMS` and already sets
`qti_thermal.netlink=false` and adds `hardware/qcom-caf/thermal-legacy-um` to
`PRODUCT_SOONG_NAMESPACES`. The device product adds only the original
`android.hardware.thermal-service.qti` AIDL service package. The Spacewar-only
fork supplies the read-only implementation while retaining the existing init RC
and VINTF fragment. The final product module list and effective VINTF still need
joint build/boot validation; there must be exactly one thermal AIDL service.

## Scope and acceptance

The source profile must use the existing, verified CPU/GPU/NPU OEM thresholds
(95/115 °C) and battery thresholds (60/65 °C) for Android reporting. The device
runtime confirmed `battery` reports 25000 m°C; no BCL or inferred SKIN reporting
is enabled. Real compute/battery values are exposed, but Android SKIN status and
headroom are not restored by this profile. `quiet-therm-usr` is not calibrated
Nothing shell telemetry. HBM, kernel, vendor blobs, thermal-engine configs,
and all existing thermal protection mechanisms remain unchanged.

The native Qualcomm thermal HAL exec label/domain already exists. Its shared
SELinux policy permits thermal sysfs writes, so this patch adds no SELinux rules
and does not claim that SELinux enforces read-only operation. No-write behavior
is enforced in the paired source profile, not by narrowing shared platform policy.

After joint approval, verify on the device: native AIDL service binds and HAL
is ready only with genuine values; CPU/GPU/NPU/battery read correctly; callbacks
and sensor failures behave as documented without dummy values; SELinux remains
enforcing; read-only before/after comparison confirms existing trip-point values
and ThermalEngine operation are unchanged. Do not induce unsafe temperatures to
exercise shutdown. Actual client boot, callback behavior and runtime protection
regression tests remain open; no ROM build was performed in preparation.
