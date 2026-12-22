# Android

RecompLauncher can install an Android APK named like `WinningEleven2001Recomp-v0.1.0-android-arm64.apk`.

This title is a standard PSXRecomp project. The PSXRecomp revision vendored here builds a desktop player for Windows, Linux, and macOS. It does not include an Android runtime, SDL Android activity, or APK packager, so this repository cannot produce a playable Android build yet.

When the engine gains that target:

- Keep one package name and one release signing key.
- Raise `versionCode` every release.
- Ship a signed arm64 APK, not a zip and not a debug key.
- Keep memory-card saves where RecompLauncher can back them up, or add the save door from the RecompLauncher docs.
- Ask for the player's disc with Android's file picker.

Do not commit a keystore or its passwords.
