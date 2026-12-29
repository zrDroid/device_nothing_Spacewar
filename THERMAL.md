# Spacewar thermal telemetry (read-only profile)

This device change depends on the paired source change in
`zrDroid/android_hardware_qcom_thermal`, branch `lineage-24.0-legacy-um`.
The fork is shared by all legacy-UM products in the buildbot. It retains one
native module, `android.hardware.thermal-service.qti`, and the default upstream
behavior. Only Spacewar opts in with
`$(call soong_config_set_bool,qti_thermal,spacewar_read_only,true)`.
Do not enable this flag on Sweet or any other device. Before building, verify
that the manifest resolves the legacy-UM path to the fork containing the opt-in
implementation, rather than the unmodified upstream service (same module name).

## Buildbot local manifest

The two entries below belong in the shared local manifest (roomservice.xml).
No product-specific manifest or Buildbot change is required if the replacement
is already present.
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
`PRODUCT_SOONG_NAMESPACES`. The device product selects the original
`android.hardware.thermal-service.qti` AIDL service package and enables the
Spacewar-only boolean. For other legacy-UM devices (including Sweet), unset or
false selects the original upstream code, sensor configuration and netlink
behavior. The shared fork retains the native init RC and VINTF fragment. The
final product module list, effective Soong variables and VINTF still need joint
build/boot validation; there must be exactly one thermal AIDL service.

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
