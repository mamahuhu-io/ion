# Signing Setup

Signing identities authenticate a publisher. Contributors do not need Ion's
production credentials to read the source or run repository/model checks.
Distribution builds require the publisher's own accounts and credentials.

## macOS

For GitHub-hosted CI, follow [GitHub Actions release configuration](github-actions-setup.md). It imports credentials from Secrets into a disposable Keychain and restores/removes its temporary signing state. The variables below describe the existing local release interface.

The release wrapper reads these values from the current process environment:

| Variable                     | Purpose                                                                        |
| ---------------------------- | ------------------------------------------------------------------------------ |
| `ION_APPLE_TEAM_ID`          | Apple Developer team authorized for this build                                 |
| `ION_SIGNING_IDENTITY`       | Developer ID Application certificate identity; required for notarization       |
| `ION_KEYCHAIN_PROFILE`       | Local `notarytool` Keychain credential profile name; required for notarization |
| `ION_PROVISIONING_PROFILE`   | Matching Developer ID profile, default `io.mamahuhu.ion`                       |
| `ION_SIGNING_KEYCHAIN`       | Optional explicit Keychain for Xcode/codesign                                  |
| `ION_NOTARY_KEYCHAIN`        | Optional Keychain containing the notarytool credential profile                 |
| `ION_NOTARY_TIMEOUT_SECONDS` | Submission wait deadline; defaults to 1800 seconds                             |
| `ION_GHOSTTY_ZIG`            | Optional terminal-core compiler executable; align with Zig 0.17.x in PATH      |

Import the certificate and private key into the publisher's local Keychain or
protected CI signing environment. Store notarization credentials interactively
with `xcrun notarytool store-credentials <profile-name>`. Keep passwords out of source files, logs, screenshots and shell history. CI reads
Secrets from its environment and does not log credential-bearing tool arguments.

The certificate, profile, team, Keychain access groups and Production CloudKit
entitlements must agree. The release verifier rejects mismatches. See
[the macOS release wrapper](macos-release-script.md) for the commands; running
with `--notarize` uploads the artifact to Apple and is a publishing-stage action.

Bundle IDs, CloudKit container IDs, team IDs and verification public keys are
identifiers, not private credentials. Preserve the installed Ion identity to
maintain access to existing settings, credentials and cloud data. For a fork,
use separate app IDs, containers, profiles, data paths and update infrastructure;
do not attempt to sign against or migrate the original product's data implicitly.

## iPhone and iPad

Follow [the iOS archive guide](../dist/ios/README.md). A development archive or
unsigned compile audit is not an App Store distribution package. Export must
use the correct Apple Distribution identity, provisioning profile and Production
CloudKit entitlements. TestFlight and App Store upload are separate operations.

## Windows

The release pipeline produces current-user EXE installers from verified portable
ZIPs for x64 and ARM64. RSA update/installer metadata signatures do not establish
Windows Authenticode trust. The current EXEs remain unsigned by Authenticode.
Validate installation, upgrade, rollback and removal on native Windows before
distribution. Keep private signing keys and service credentials outside Git. See
[Windows installation and updates](windows-installation-and-updates.md).

## Update signing

Sparkle verification uses a public Ed25519 key embedded in the app. Confirm
that the release publisher owns its matching private key before enabling updates.
Keep the private key in the Keychain or a protected secret store. Apple code
signing and Sparkle update signing serve different checks; both are required
when distributing signed updates. Feeds remain disabled until independently
validated.
