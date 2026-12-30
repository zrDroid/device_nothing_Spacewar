# Spacewar thermal HAL

Spacewar selects the original LineageOS Qualcomm Legacy AIDL service
`android.hardware.thermal-service.qti`. The common Qualcomm configuration
selects the legacy-UM namespace and non-netlink backend for lahaina.
The proprietary ThermalEngine and the existing kernel fix for
`quiet-therm-usr` (AOSPA commit `3fc8283c`) remain unchanged.

## Shared buildbot manifest

Remove both of the previous thermal fork override entries from the shared
`roomservice.xml`:

```xml
<remove-project name="LineageOS/android_hardware_qcom_thermal" path="hardware/qcom-caf/thermal-legacy-um" />
<project name="zrDroid/android_hardware_qcom_thermal" path="hardware/qcom-caf/thermal-legacy-um" remote="github" groups="qcom,lanai-vendor" revision="lineage-24.0-legacy-um" />
```

No replacement entry is necessary: crDroid 17.0's `snippets/lineage.xml`
already provides the original LineageOS project at this path, revision
`lineage-24.0-legacy-um`. This restores the shared upstream HAL for Spacewar
and Sweet, without changing Land's existing thermal implementation or the
separate `hardware/qcom-caf/thermal` project.

The shared local manifest is maintained on the buildbot, not in this device
repository. Apply the removal before the next regular source sync.
