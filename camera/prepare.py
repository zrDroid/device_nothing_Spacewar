#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Stage an optional, hash-verified Spacewar camera product from local authorized inputs."""

import argparse
import hashlib
import shutil
import tempfile
from pathlib import Path
from xml.etree import ElementTree

SOURCE = Path(__file__).resolve().parent
DEST = "vendor/nothing/camera-zrdroid"
REUSE = (
    "libarcsoft_singlecam_bokeh",
    "libarcsoft_high_dynamic_range",
    "libarcsoft_dualcam_refocus_image",
    "libarcsoft_dualcam_refocus_video",
)
COMPUTE = {
    "libarcsoft_dark_vision_raw",
    "libarcsoft_portrait_super_night_raw",
    "libarcsoft_super_night_raw",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def generate(root, apk, vendor):
    device = root / "device/nothing/Spacewar"
    native = root / "vendor/nothing/Spacewar"
    dest = root / DEST
    if not (device / "device.mk").is_file() or not (native / "Android.bp").is_file():
        raise ValueError("Select the synced Spacewar Android source root.")
    if dest.exists() or dest.is_symlink():
        raise ValueError(f"{dest} already exists; move it aside explicitly before restaging.")

    expected = {}
    files = {}
    for line in (SOURCE / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split(maxsplit=1)
        expected[name] = sha
        files[name] = apk if name == "NTCamera.apk" else vendor / name.removeprefix("vendor/")
        if digest(files[name]) != sha:
            raise ValueError(f"Hash mismatch: {name}")

    libs = [Path(name).stem for name in files if name.startswith("vendor/lib64/")]
    # Preserve the normal LOS vendor. Check that the exact expected module names
    # are present and that the optional modules do not collide with it.
    native_bp = (native / "Android.bp").read_text()
    for name in (*REUSE, "libmpbase", "libOpenCL", "libcdsprpc"):
        if f'name: "{name}"' not in native_bp:
            raise ValueError(f"Required LOS vendor module missing: {name}")
    for name in libs:
        if f'name: "{name}"' in native_bp:
            raise ValueError(f"Refuse to replace native LOS module: {name}")

    # Only the existing same-device features and camera IDs are retained.
    # Do not import crDroid's forced MFNR=0, or substitute a new MFNR value.
    feature = files["vendor/etc/camera/camera_feature.xml"].read_text()
    disabled = '    <feature name="MFNR" value="0"/>\n'
    if feature.count(disabled) != 1:
        raise ValueError("Unexpected upstream feature XML")
    feature = feature.replace(disabled, "")
    ElementTree.fromstring(feature)
    ElementTree.parse(files["vendor/etc/camera/camera_config.xml"])

    plain = (device / "configs/public.libraries.txt").read_text()
    existing = {line.split()[0] for line in plain.splitlines()
                if line.strip() and not line.lstrip().startswith("#")}
    additions = [f"{name}.so 64" for name in sorted((*REUSE, *libs))
                 if f"{name}.so" not in existing]
    public = plain.rstrip() + "\n" + "\n".join(additions) + "\n"

    bp = [
        '// SPDX-License-Identifier: Apache-2.0\n'
        '// Generated locally; no camera blobs belong in the device repository.\n'
        'soong_namespace { imports: ["vendor/nothing/Spacewar"] }\n',
        'android_app_import {\n'
        '    name: "NTCamera",\n'
        '    apk: "NTCamera.apk",\n'
        '    certificate: "platform",\n'
        '    privileged: true,\n'
        '    dex_preopt: { enabled: false },\n'
        '}\n',
    ]
    for name in libs:
        dependencies = ["libmpbase", "liblog", "libc", "libm", "libdl"]
        if name in COMPUTE:
            dependencies += ["libOpenCL", "libcdsprpc"]
        deps = ", ".join(f'"{item}"' for item in dependencies)
        bp.append(f'''cc_prebuilt_library_shared {{
    name: "{name}",
    owner: "nothing",
    srcs: ["vendor/lib64/{name}.so"],
    shared_libs: [{deps}],
    compile_multilib: "64",
    soc_specific: true,
    prefer: true,
    strip: {{ none: true }},
}}
''')

    copy_files = (
        ("public.libraries.txt", "$(TARGET_COPY_OUT_VENDOR)/etc/public.libraries.txt"),
        ("vendor/etc/camera/camera_config.xml", "$(TARGET_COPY_OUT_VENDOR)/etc/camera/camera_config.xml"),
        ("vendor/etc/camera/camera_feature.xml", "$(TARGET_COPY_OUT_VENDOR)/etc/camera/camera_feature.xml"),
        ("privapp-permissions-NTCamera.xml", "$(TARGET_COPY_OUT_SYSTEM)/etc/permissions/privapp-permissions-NTCamera.xml"),
        ("nothing-hiddenapi-package-allowlist.xml", "$(TARGET_COPY_OUT_SYSTEM)/etc/sysconfig/nothing-hiddenapi-package-allowlist.xml"),
    )
    make = (
        "# SPDX-License-Identifier: Apache-2.0\n"
        f"PRODUCT_SOONG_NAMESPACES += {DEST}\n"
        "PRODUCT_PACKAGES += NTCamera " + " ".join(libs) + "\n"
        + "".join(f"PRODUCT_COPY_FILES += {DEST}/{src}:{target}\n"
                  for src, target in copy_files)
    )

    # Validate all inputs before publishing the local product. No network access,
    # no APK/ELF patching and no writes to the original vendor, even on failure.
    with tempfile.TemporaryDirectory(prefix=".camera-zrdroid-", dir=dest.parent) as tmp:
        stage = Path(tmp) / "product"
        stage.mkdir()
        for name, path in files.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            if digest(target) != expected[name]:
                raise ValueError(f"Source changed during copy: {name}")
        (stage / "vendor/etc/camera/camera_feature.xml").write_text(feature)
        (stage / "Android.bp").write_text("\n".join(bp))
        (stage / "camera.mk").write_text(make)
        (stage / "public.libraries.txt").write_text(public)
        # Only the requested privileged Android-17 permission is allowlisted.
        # Signature permissions follow native platform signing; no runtime
        # camera, microphone, storage or location pre-grants.
        (stage / "privapp-permissions-NTCamera.xml").write_text(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<permissions><privapp-permissions package="com.nothing.camera">\n'
            '    <permission name="android.permission.CONTROL_DEVICE_LIGHTS"/>\n'
            '</privapp-permissions></permissions>\n'
        )
        (stage / "nothing-hiddenapi-package-allowlist.xml").write_text(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<config><hidden-api-whitelisted-app package="com.nothing.camera"/></config>\n'
        )
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"{dest} appeared during staging")
        stage.rename(dest)
    print(f"Prepared {dest}; no build or installation started.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android-root", type=Path, default=Path.cwd())
    parser.add_argument("--apk", type=Path, required=True, help="Verified crDroid 41ac05a APK")
    parser.add_argument("--vendor", type=Path, required=True, help="Local authorized reference vendor directory (contains lib64 and etc)")
    args = parser.parse_args()
    try:
        generate(args.android_root.resolve(), args.apk.resolve(), args.vendor.resolve())
    except (OSError, ValueError, ElementTree.ParseError) as error:
        parser.exit(1, f"Camera preparation stopped: {error}\n")


if __name__ == "__main__":
    main()
