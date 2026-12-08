# mario-contra-android

Android packaging for the **mario-contra** NES core (`sidoab18-hue/mario-contra`).

The ROM is built by the core repo; this repo only *consumes* it, verifies the
ROM contract, embeds the emulator core, and produces Android artefacts entirely
inside GitHub Actions (no local SDK, no local Gradle, no local build).

## What ships

| artefact | content |
|---|---|
| `dist/mario-contra-<ver>-universal.apk` | WebView shell + bundled emulator + ROM |
| `dist/mario-contra-<ver>.aab` | Play-Store style bundle (same payload) |
| `dist/payload/` | unpacked payload: `rom/`, `emulator/`, `web/`, `manifest.json` |
| `dist/verification.json` | ROM contract + sha256 of every file |

## Layout

```
app/src/main/AndroidManifest.xml     shell manifest (no internet permission needed)
app/src/main/java/.../MainActivity.kt WebView activity that loads the bundled player
app/src/main/assets/web/index.html    offline player page (canvas + touch controls)
app/build.gradle.kts                  app module (AGP, minSdk 21)
packaging/android/manifest.json       payload descriptor
tools/android/pack.py                 assembles payload + writes verification.json
tools/android/verify_rom.py           ROM contract gate
tools/fetch_rom.py                    pulls the ROM from the core repository
tools/proof/android_frames.sh         emulator proof frames (same harness as the core)
```

## CI

`.github/workflows/android-build.yml` on `ubuntu-24.04`:
checkout → fetch the ROM → verify → assemble payload → Gradle `assembleDebug`
→ `bundleRelease` (unsigned artefacts are named as such) → upload.
The Gradle step uses the runner's Android SDK; a ROM gate failure stops the
build before anything is packaged.
