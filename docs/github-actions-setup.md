# GitHub Actions release configuration

Configure these values manually in the target GitHub repository. No credential values belong in source, issues or chat. This workflow is not enabled by configuring Secrets alone; it must be committed to the default branch and manually dispatched.

## 1. Create the `release` environment

Open **Settings → Environments → New environment → `release`**. Add the Environment secrets and Environment variables below. Repository/organization secrets are also usable if they are accessible to this repository, but keep the signing configuration together to avoid mismatched keys. Restrict this environment to the intended release branch; reviewer requirements can be configured according to the maintainer's policy.

## 2. Required Environment secrets

| Exact name                        | Value                                                                                                                                                                                                               |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `APPLE_CERTIFICATE`               | Base64 of the Developer ID Application `.p12` exported **with its private key**. A `.cer` file is insufficient.                                                                                                     |
| `APPLE_CERTIFICATE_PASSWORD`      | Password used to protect that `.p12`.                                                                                                                                                                               |
| `APPLE_SIGNING_IDENTITY`          | Full certificate identity, e.g. `Developer ID Application: Your Publisher (ABCDEFGHIJ)`. Use the actual identity for your Team ID.                                                                                  |
| `APPLE_ID`                        | Apple Developer account email authorized to notarize for the selected team.                                                                                                                                         |
| `APPLE_PASSWORD`                  | Apple **app-specific password** for notarization, not the ordinary account password.                                                                                                                                |
| `APPLE_TEAM_ID`                   | The 10-character Apple Developer Team ID matching the certificate and Ion profile.                                                                                                                                  |
| `ION_PROVISIONING_PROFILE_BASE64` | Base64 of the **Ion macOS Developer ID distribution** `.provisionprofile`. Not an iOS, development, or Mac App Store profile.                                                                                       |
| `ION_SPARKLE_PRIVATE_KEY`         | Existing Sparkle private-key file contents exported by Sparkle's `generate_keys -x`. Paste the file content as exported; do not base64-encode the exported text a second time. Must match `ION_SPARKLE_PUBLIC_KEY`. |
| `ION_WINDOWS_UPDATE_PRIVATE_KEY`  | Existing Windows update RSA private key in PEM format, at least 3072 bits. Must match `ION_WINDOWS_UPDATE_PUBLIC_KEY`.                                                                                              |

Configure credentials from the publisher's securely retained originals, or authorize appropriate organization Secrets for this repository. GitHub does not reveal saved Secret values for copying.

The first seven entries configure macOS Apple signing/notarization. The next two configure update-package signing. Apple code-signing identities, Sparkle keys and Windows RSA keys serve separate contracts and are not interchangeable.

For the certificate/profile Secrets, macOS can copy the Base64 value directly to the clipboard without displaying it:

```sh
base64 -i /path/to/DeveloperID.p12 | pbcopy
base64 -i /path/to/Ion.provisionprofile | pbcopy
```

Run these separately and paste each clipboard value into its matching Secret. Do not commit these files or run these commands on an untrusted machine. Existing signing identities/keys should be retained rather than regenerated solely for CI.

The Ion profile must authorize all of:

- Explicit application identifier `TEAM_ID.io.mamahuhu.ion`.
- The matching Keychain access group.
- `iCloud.io.mamahuhu.ion`, CloudKit and the Production environment.
- The exact Developer ID certificate/private key imported from the `.p12`.

The workflow checks profile expiry, type, team, capabilities and the imported certificate before building. An existing publisher certificate can be reused only when it belongs to the selected team and is authorized by this Ion profile.

### Android signing Secrets

Android APK builds additionally require these four Secrets in the same `release` environment. The independent **Build Android APK** workflow needs only these Android Secrets.

| Exact name                    | Value                                                                                      |
| ----------------------------- | ------------------------------------------------------------------------------------------ |
| `ION_ANDROID_KEYSTORE_BASE64` | Base64 of the existing Ion Android production keystore, including its private signing key. |
| `ION_ANDROID_STORE_PASSWORD`  | Existing keystore password.                                                                |
| `ION_ANDROID_KEY_ALIAS`       | Existing signing key alias.                                                                |
| `ION_ANDROID_KEY_PASSWORD`    | Existing key password.                                                                     |

The public certificate SHA-256 is pinned in `android/release-certificate.sha256`; the workflow refuses another certificate. This is an Android application signature, not a paid Windows certificate. Use the existing local identity to retain upgrade continuity; configuring CI does not justify creating another key. Follow [Android configuration steps](android-github-actions.md). Do not put these values in source or chat.

## 3. Environment variables

| Exact name                      | Required | Value                                                                                                                                                                    |
| ------------------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `ION_SPARKLE_PUBLIC_KEY`        | Yes      | Base64 Ed25519 public key, decoding to 32 bytes, matching the existing Sparkle private key.                                                                              |
| `ION_WINDOWS_UPDATE_PUBLIC_KEY` | Yes      | Base64 DER SubjectPublicKeyInfo RSA public key matching the Windows update private key. This is not PEM text or a certificate.                                           |
| `ION_XCODE_VERSION`             | Optional | Default `26.6`. Select an Xcode version actually installed on the `macos-26` image and compatible with Ion. The job fails explicitly if the requested version is absent. |

No custom PAT is required: GitHub supplies `GITHUB_TOKEN` for the existing preflight/publish jobs. The repository identity is taken from `github.repository`.

You no longer need to configure `ION_APPLE_TEAM_ID`, `ION_SIGNING_IDENTITY`, `ION_KEYCHAIN_PROFILE` or `ION_SPARKLE_BIN_DIR` as GitHub Variables. The workflow derives the first three from the Apple Secrets and its temporary Keychain, and locates the pinned Sparkle tools in Xcode's resolved artifacts. These names remain available for existing **local** release commands where documented.

## 4. GitHub-hosted build runners

The **macOS release job** runs on GitHub-hosted `macos-26-intel` and builds a Universal app. It installs Zig 0.17.1 with hard-coded upstream SHA-256 verification, Nushell, CMake, gettext, Pandoc, Python 3.12/OpenSSL and a release-tools virtual environment (`cryptography==51.0.1`). The image's existing Python 3.12 is reused when available to avoid Homebrew link conflicts. Xcode is selected explicitly; Metal is checked and downloaded if missing. Homebrew tool versions and Python package versions are logged. Sparkle is resolved using the project's checked-in Swift package pin.

Release builds require generated manuals and explicitly pass `-Demit-docs=true`. Zig packages and the Zig build cache are retained between release attempts; signing Keychains, profiles and credentials are outside those cache paths.

The Windows build uses GitHub-hosted runners too:

- `windows-native`: `ubuntu-24.04` cross-builds both Windows architectures. The bootstrap script installs Zig 0.17.1 and 0.15.2 with pinned SHA-256 verification, Python 3.12+, CMake, Ninja, Make, Perl and patch. `ION_CORE_ZIG` and `ION_LEGACY_ZIG` select the two compilers; SSH uses the legacy compiler. This job does not receive Apple signing Secrets.
- `windows`: `windows-2025` publishes x64 and ARM64 applications, audits their embedded update configuration and signs their update packages. `actions/setup-dotnet` installs the exact SDK from `windows/global.json`; the job verifies Python and OpenSSL before packaging.

The Android job uses GitHub-hosted `ubuntu-24.04`, Java 17, Android SDK 36, build tools 35.0.0, NDK 28.2.13676358, CMake 3.22.1 and checksum-pinned Zig 0.17.1. Gradle 8.13 is verified by the checked-in wrapper hash. Signing Secrets are exposed only in credential-check/signing steps. A private temporary keystore is removed on normal completion/failure, with an `always()` cleanup for interrupted runs. Only the signed APK and public metadata/checksums are uploaded. The merged validation job installs Android build tools to verify the actual APK independently.

No self-hosted runner registration is required. Hosted runner capacity can still delay job startup. Local build prerequisites remain documented in [Windows development](../windows/README.md).

The Developer ID certificate embedded in the `.p12` must match a certificate authorized by the Ion profile. Matching certificate names and Team IDs alone is insufficient: a team can have several certificates with identical names. On a mismatch, the signing setup reports public certificate fingerprints and whether the configured identity name matched, without printing private keys or passwords. Select the existing CI certificate when regenerating the profile and update `ION_PROVISIONING_PROFILE_BASE64` with the downloaded profile.

## 5. What a run does

In Actions choose **Build release and online updates → Run workflow**, enter the stable `X.Y.Z` version and initially leave `publish=false`.

1. Existing version/build/tag preflight runs.
2. The macOS job installs its toolchain, runs offline tests, creates a random-password temporary Keychain, imports the certificate/profile, and stores validated notary credentials in that Keychain.
3. The existing universal build signs and notarizes the app, staples its ticket, then signs/notarizes/staples the DMG. Each submission has a 30-minute wait deadline and must return `Accepted`; rejected or timed-out submissions cannot continue to packaging.
4. Sparkle ZIP/appcast, Windows ZIP/EXE and the Android signed universal APK are produced. Merged-asset validation verifies all platforms and generates the complete `SHA256SUMS`.
5. Only `publish=true` enables the final draft/upload/publish step. A build-only run still uploads to **Apple** for notarization and stores workflow artifacts on GitHub.
6. An `always()` step restores the original Keychain search list/profile and removes the temporary Keychain, certificate and profile files. A failed setup also attempts immediate cleanup. If notarization failed, only the notary JSON diagnostics are retained in a separate seven-day workflow artifact; no Keychain, `.p12`, profile or signing state is uploaded.

No request to Apple or GitHub workflow dispatch is performed by local offline tests. The first real run still needs inspection of the signed/notarized assets and actual upgrade acceptance; a successful static check does not prove the configured credentials or hosted toolchain are usable.

See [online-update contract](github-release-updates.md), [local signing setup](signing-setup.md) and [release script](macos-release-script.md).
