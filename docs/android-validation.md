# Android candidate validation

Applies to the Android client. This is a repeatable procedure, not a
record that a particular version passed. Record results privately for each exact
commit, version code, APK hash, certificate, OS and device. Public release notes
should report supported scope, known issues and completed acceptance without
including device identifiers, local paths or credentials.

## Build and isolate

Use the pinned tools in [Android development](../android/README.md). Build both
ABIs before running Gradle:

```sh
python3 android/scripts/build-native.py
android/gradlew -p android :data:testDebugUnitTest :app:lintRelease :app:assembleQa
```

Use an isolated emulator or dedicated test device and the QA application ID
`io.mamahuhu.ion.android.qa`. Start the synthetic loopback SSH/DAV fixture as
described in the Android README, then run:

```sh
android/gradlew -p android :app:connectedQaAndroidTest -PionTestBuildType=qa
```

Never use production vaults, SSH keys or cloud accounts as disposable fixtures.
Test TLS trust must be injected only into tests; verify that the production DAV
client rejects the self-signed fixture. Test services and generated keys belong
in ignored build directories and must be excluded from production artifacts.

## Automated coverage to review

- Apple v1 crypto compatibility, wrong-password preservation, password changes,
  recovery keys, encrypted backup/restore and interrupted storage recovery.
- Strict parsing and limits, import rollback, local credential binding and
  encrypted shared projection; private keys and trust remain local.
- ANSI/Unicode rendering, resize, search, selection, bracketed paste and IME.
- Password and supported private-key authentication, first-use host trust,
  changed-key refusal and concurrent trust changes.
- HTTPS DAV round trips, join previews, conditional writes/locks, cancellation,
  record conflicts and simultaneous password changes.
- Navigation between terminal home, hosts, settings, sync, WebDAV configuration,
  trust, privacy, backups and host editing; cancellation and saved preferences.

Record actual test counts and failures from the run; do not reuse historical
counts as evidence. Compilation and fixture tests do not prove device acceptance.

## Signed artifact checks

Build with the existing publisher identity using
[Android release configuration](android-github-actions.md). Verify the actual APK
with `apksigner`, `aapt`, `zipalign` and the repository's native-payload checks.
Confirm package/version, expected certificate, both ABIs, 16 KiB ELF/ZIP alignment,
non-debuggable production settings, bundled licenses and absence of test assets.
An aligned APK still needs a runtime check on a 16 KiB-page device.

Candidate packaging copies this procedure as `VALIDATION.md`; it does not certify
that any checks passed. Keep completed results separate from the public artifacts.

## Device acceptance

- Biometric/device-credential enrollment, cancellation, invalidation, password
  fallback and screen-lock changes on real hardware.
- Notification permission/revocation, screen-off, OEM background limits, network
  transitions and process death. Do not promise indefinitely live sessions.
- TalkBack, tablet/landscape, large fonts, file providers, non-Latin IMEs,
  keyboard shortcuts and sustained terminal rendering.
- Minimum supported Android version and a real 16 KiB-page runtime.
- Real cross-platform vault/WebDAV round trips against a dedicated server,
  including TLS configuration, conflicts and reconnect after connectivity loss.
- Fresh install and same-signature upgrade with isolated representative data;
  preserve settings, vault, recovery archives and credentials. Do not uninstall
  a production app as a testing shortcut.

Store submissions separately require listing/screenshots, privacy and data-safety
review, foreground-service declarations and store review. See the
[release checklist](release-checklist.md) for the remaining publication gates.
