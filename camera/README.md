# Optional Nothing Camera for Spacewar

This is the first **review-only** Camera 12.0.01.81.00 (120015100) product integration. It is not a camera-HAL update. When the local product is absent, the regular LOS hardware configuration, native public library allowlist, Aperture, roomservice and four-project Spacewar manifest remain unchanged.

## Inputs and provenance

- OEM: Nothing Phone (1), NOS 3.2 `Spacewar-V3.2-260618-1045`.
- Stock import: [3ad6a6e](https://github.com/crdroidandroid/vendor_nothing_camera-Spacewar/commit/3ad6a6e16b41057e827a1a30d76b52c2be614b2a). Stock APK SHA-256 `63ca075bc853e04a1242ab2735e05fedff059844ac12815e736060ef02e927d3`.
- App corrections: [41ac05a](https://github.com/crdroidandroid/vendor_nothing_camera-Spacewar/commit/41ac05aa3ad012679378a12e36aba1b0b14b269a), the immediate child of that import, changes only NTCamera.apk. Fixes the deferred-preview session configuration, HFR120 capture rate, SR reprocess request parameters and Bokeh-calibration exception. Preserve the native commit's author, date and message with cherry-pick -x; do not reconstruct it via the GitHub API.
- Native inputs: [crDroid Spacewar vendor 1df7149](https://github.com/crdroidandroid/proprietary_vendor_nothing_Spacewar/tree/1df7149a09a8ddaa03270dfb0aa0cebf380933ef/proprietary/vendor), 11 extra ARM64 ArcSoft libraries and two app-specific same-device camera XML files. All 14 local inputs are checked against SHA256SUMS before the product is staged; original APK and ELF bytes are not modified. The three Night RAW direct DT_NEEDED closures include OpenCL/CDSP, not Sweet's HTA/NPU shim. The app already includes 34 ARM64 JNI libraries.
- These are identity references, **not redistribution licenses**. The components remain Nothing/ArcSoft proprietary; their public upstream availability does not establish permission to redistribute them. This PR contains only original integration source, hashes and documentation. Use legitimately obtained, authorized local inputs; review distribution rights before distributing any resulting ROM. Do not publish a new binary fork or upload the staged directory.

## Prepare locally, after foundation acceptance

The existing base ROM build/boot should be accepted first. Then, from the Android source root with this reviewed Device branch checked out, use an authorized camera-source checkout **outside** the Android tree. If obtaining that checkout from the existing upstream is authorized, the exact native Git sequence is:

```bash
CAM_REF=$(mktemp -d)
git clone --filter=blob:none --no-checkout https://github.com/crdroidandroid/vendor_nothing_camera-Spacewar.git "$CAM_REF"
git -C "$CAM_REF" sparse-checkout init --no-cone
git -C "$CAM_REF" sparse-checkout set --no-cone /proprietary/system/priv-app/NTCamera/NTCamera.apk
git -C "$CAM_REF" switch --detach 3ad6a6e16b41057e827a1a30d76b52c2be614b2a
git -C "$CAM_REF" cherry-pick -x 41ac05aa3ad012679378a12e36aba1b0b14b269a
git -C "$CAM_REF" diff --exit-code 41ac05aa3ad012679378a12e36aba1b0b14b269a HEAD -- proprietary/system/priv-app/NTCamera/NTCamera.apk
git -C "$CAM_REF" show -s --format=fuller HEAD
```

All commands assume ordinary native Git identity is already configured. On any failure stop, especially a binary conflict: do not blindly import Glyph changes or silently use a different APK. A pre-existing authorized checkout of the exact corrected APK may also be used. The history remains in that source checkout.

Use the local reference vendor directory containing `lib64/` and `etc/camera/`; if obtaining it from the documented upstream is authorized, the following sparse checkout obtains only the referenced paths:

```bash
VENDOR_REF=$(mktemp -d)
git clone --filter=blob:none --no-checkout https://github.com/crdroidandroid/proprietary_vendor_nothing_Spacewar.git "$VENDOR_REF"
git -C "$VENDOR_REF" sparse-checkout init --no-cone
awk '$2 ~ /^vendor\// {print "/proprietary/" $2}' device/nothing/Spacewar/camera/SHA256SUMS |
    git -C "$VENDOR_REF" sparse-checkout set --no-cone --stdin
git -C "$VENDOR_REF" switch --detach 1df7149a09a8ddaa03270dfb0aa0cebf380933ef
```

Use the checked-out APK and vendor bytes as local inputs (or substitute your own paths to authorized matching inputs):

```bash
python3 device/nothing/Spacewar/camera/prepare.py \
    --apk "$CAM_REF/proprietary/system/priv-app/NTCamera/NTCamera.apk" \
    --vendor "$VENDOR_REF/proprietary/vendor"
```

Requires Python >=3.11. The script has no network operations. It refuses to modify an existing camera product, refuses a native module collision or mismatched input, and publishes only a completed local `vendor/nothing/camera-zrdroid` directory. No separate vendor repository, global dependency declaration or duplicate `roomservice.xml` is necessary. `device.mk` includes the product only if present. Rollback before the next build: move the entire optional directory out of the source tree; no native vendor file needs restoring.

## Scope of the generated product

- One privileged platform-signed NTCamera module, dexpreopt setting as in the original app integration. **No Aperture override and no NothingExperience.** No GApps/Lens feature advertisement, raw sysfs Glyph workaround, fake light session, extra camera provider, global framework change, or new HAL.
- The APK's AndroidManifest was decoded: only CONTROL_DEVICE_LIGHTS of its requested permissions is signature|privileged in the Android 17 manifest. Add the package-specific system privapp declaration and package-specific hidden-API allowlist; the signature-only permissions follow existing platform signing. No automatic location, camera, media or microphone grants. No new SELinux rule: no denial against the accepted baseline has been demonstrated. Keep enforcing; any necessary correction must target the actual object/subject and failure.
- Preserve the LOS public list verbatim and append exactly 15 needed ARM64 ArcSoft SONAMEs (11 new and 4 already available vendor libraries). Keep existing libmpbase, OpenCL and CDSP unchanged. Existing libmpbase and HDR detection also occur inside the APK; they are not newly exported. No general HAL export or duplicate modules. Native ELF checks remain enabled.
- Preserve the upstream same-device camera IDs and five existing feature declarations. Remove only the forced `MFNR=0` entry; do not assert MFNR=1, invent capabilities or set any MFSR/MFNR system property. No replacement of `camxoverridesettings.txt`, vendor HAL, sensor calibration or kernel.
- The Camera2 HAL, normal camera/preview and vendor hardware paths remain independently testable with Aperture.

## Static acceptance and open runtime questions

Actual 41ac05a APK hash and ZIP integrity checked; manifest package/version, 34 JNI libraries and their direct ELF dependencies inspected, 11 additional actual native libraries checked by SHA-256 and readelf. Local staging succeeded using those exact files; all 11 generated Soong dependency sets matched DT_NEEDED. XML parse, native whitelist preservation, exactly one destination in both disabled/enabled make paths, byte-identical staged APK and native libraries, existing-directory refusal and hash-mismatch abort verified. No ROM build, Soong end-to-end/ELF build check, installation, camera launch or physical hardware tests were run.

This is an experimental first integration, not a feature-complete camera:
- Start/close/reopen, real main/wide/front IDs, 1x preview/photo/storage, permissions, Aperture and other Camera2 clients; 1080p/4K/HFR and audio independently check. Native aux policy remains unchanged; do not replace a package allowlist with a Nothing-only value.
- **2x/zoom and Night are open**: crDroid reports no saved 2x frame on the unsupported in-app path ([8f7c594](https://github.com/crdroidandroid/vendor_nothing_camera-Spacewar/commit/8f7c59456df4dd077ebb52f76acdd7081dbd0b7d)). That later binary commit follows a Glyph-sysfs APK edit; blindly cherry-picking the APK would import unrelated code. The minimal truthful fallback is a separate targeted app correction, after observing this build, not a global MFSR/NR disable. Night/SR remain development goals; no dummy media.offline service, no experimental remosaic enable, no permanent hide of Night.
- Verify ArcSoft PreProcess/Process return codes, DSP/OpenCL errors, AVC and capture result/RAW metadata before changing anything. The Sweet purple-RAW failure was an actual NPU permission failure; no such evidence exists here. Only genuine native QTI/offline processing or a verified correct reprocess path can establish Night/SR functionality.
- If an initial build reports a real ELF, permission, partition-size or namespace problem, correct the specific issue; do not waive validation.

No merge or build is authorized by this draft.
