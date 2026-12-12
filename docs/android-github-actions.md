# Android APK releases with GitHub Actions

Applies to the Android client. The direct-download artifact is a signed
universal APK for ARM64 and x86_64 on Android 9 (API 28) or later. Build capability
does not establish public availability; see [platform support](platform-support.md).
An AAB is not needed for direct APK distribution.

## Configure the release environment

In the target repository, open Settings → Environments → release and configure:

| Secret                        | Value                                      |
| ----------------------------- | ------------------------------------------ |
| `ION_ANDROID_KEYSTORE_BASE64` | Base64 of the existing production keystore |
| `ION_ANDROID_STORE_PASSWORD`  | Keystore password                          |
| `ION_ANDROID_KEY_ALIAS`       | Existing signing key alias                 |
| `ION_ANDROID_KEY_PASSWORD`    | Key password                               |

Use the existing publisher identity to preserve upgrade compatibility. Configure
both password entries even when they are identical. Keep an independent secure
backup of the keystore and its configuration; CI Secrets are not a backup.

On macOS, copy the keystore's Base64 to the clipboard using a placeholder path:

```sh
base64 -i /path/to/existing-release.p12 | pbcopy
```

Paste it into the matching Secret without printing it in a log or committing it.
Keep keystores, local signing configuration and passwords outside the checkout.
The public certificate SHA-256 is pinned in
[release-certificate.sha256](../android/release-certificate.sha256). CI rejects
unsigned APKs, debug certificates and a different production certificate. Public
fingerprints may be committed; private signing material may not.

## Build an Android candidate

Run Actions → Build Android APK → Run workflow with:

- `version`: the intended `X.Y.Z` version name.
- `build`: an increasing Android version code. If omitted, the independent
  workflow uses the first-parent commit count plus the checked-in release build offset. Check it against distributed
  versions; a shorter source history must not lower the version code.

The workflow prepares pinned tools, builds both native ABIs, runs unit tests and
release lint, signs with the supplied identity and validates the APK. Missing
signing configuration fails before signing. The `android-release` artifact has:

- `Ion-vX.Y.Z-android-universal.apk`;
- `android.json` with public identity, ABI, SDK, certificate and checksum metadata;
- `SHA256SUMS`.

GitHub wraps Actions artifacts in a ZIP; extract the APK before testing. This
workflow does not create a Release, install on a device or upload to Google Play.
Complete [Android validation](android-validation.md) for the exact candidate.

## Publish and install

The unified Build release and online updates workflow also builds Android. Only
explicit `publish=true` after all platform validation enables publication of the
raw APK as a GitHub Release asset. See [release configuration](github-actions-setup.md)
for other platforms' credentials and the effects of a build-only run.

Users install the APK through Android's package installer, which may require
permission for the browser or file manager to install applications. An upgrade
requires the same package ID (`io.mamahuhu.ion.android`), a compatible production
signature and a higher version code. Never resolve a signing mismatch by asking
users to uninstall and lose local data. Android currently uses manual APK upgrades;
there is no in-app updater in this workflow.

For local builds and signing, see [Android development](../android/README.md).
