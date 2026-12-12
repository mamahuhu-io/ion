# macOS Release Packaging Script

Script: [dist/macos/build_release.sh](../dist/macos/build_release.sh). Run from the project root. It is intended for dual-architecture macOS releases; it does not install or launch the GUI, push Git, upload to a download site, or modify the Sparkle update feed.

## Release Packaging

Notarization mode rejects uncommitted or untracked source changes before signing or creating outputs. Local verification mode may use a dirty worktree and records that state.

After confirming the source and verification results are suitable for release, run the following, replacing `<version>` with the actual version:

```sh
export ION_APPLE_TEAM_ID="<your Apple Developer Team ID>"
export ION_SIGNING_IDENTITY="Developer ID Application: <certificate name> (<TEAM_ID>)"
export ION_KEYCHAIN_PROFILE="<local notarytool credential profile name>"
./dist/macos/build_release.sh --version <version> --notarize --dmg
```

This command submits the app and DMG to Apple for notarization. `ION_KEYCHAIN_PROFILE` is the name of the local notarytool credential profile, not a plaintext password. Certificates, private keys, and credentials must be stored in the local Keychain in advance and must not be written into the script or Git. If the profile does not exist, run `xcrun notarytool store-credentials <profile-name>` interactively and enter the information Apple requires yourself; do not pass the password as a command-line argument or post it in chat.

The terminal core and WebDAV both use Zig 0.17.x (validated with 0.17.1). Put the same compiler in `PATH` for both. `ION_GHOSTTY_ZIG` remains an optional override for the terminal core; keep it aligned with the compiler in `PATH`.

Pandoc is required. Release builds explicitly enable generated manuals with `-Demit-docs=true`; the manuals are generated from Zig sources and remain available in source exports that omit the root `docs/` directory.

Release identity is read from environment variables: `ION_APPLE_TEAM_ID` (required), and `ION_SIGNING_IDENTITY` and `ION_KEYCHAIN_PROFILE` (required in notarization mode). The provisioning profile defaults to `io.mamahuhu.ion` and can be overridden with `ION_PROVISIONING_PROFILE`. The script stops if the certificate, provisioning profile, or CloudKit Production entitlement does not match.

## Build a Local Verification Package Only

```sh
./dist/macos/build_release.sh --version <version>
```

Notarization is not uploaded by default; output filenames include `local-signed` and cannot be treated as a notarized release installer. Only an explicit `--notarize` uploads; `--dmg` requires `--notarize`.

## Cache and Output

The default cache is `~/Library/Caches/io.mamahuhu.ion/release/DerivedData`. The first run may need to download Sparkle; later runs reuse the same cache. Each product output uses a new directory to avoid reusing an old app bundle.

If a usable cache already exists and you want to reuse it, append:

```sh
./dist/macos/build_release.sh \
  --version <version> \
  --notarize --dmg \
  --derived-data-path /tmp/ion-webdav-e-derived
```

A `/tmp` cache may be cleaned by the system; if it is missing, dependencies still need network access. The script retains the build tool's proxy handling and standard HTTP/HTTPS/ALL/NO_PROXY environment variables; it does not disable signing timestamps to work around network errors.

The default output directory is `~/Downloads/Ion-Releases/Ion-<version>-<build>.<random-suffix>/`, changeable with `--output-root <other-directory>`. On success it contains:

- `products/Release/Ion.app`: the signed app; notarization mode adds a notarization ticket when complete.
- `Ion-<version>-<build>-universal-notarized.zip` or `local-signed.zip`.
- `Ion-<version>-<build>-universal.dmg`: generated only in `--notarize --dmg` mode, and only after signing and notarization succeed.
- `SHA256SUMS`: ZIP/DMG checksums.
- `manifest.json`: version, build number, full Git commit, whether the worktree has uncommitted changes, architecture, app size, app-tree hash, and distribution-file hashes.
- `logs/`: per-stage logs. On failure, logs and intermediate artifacts are retained and no success report is produced.

## Script Flow and Versioning

1. Check tools, signing identity, and provisioning profile.
2. Build the ReleaseFast Zig core with core symbol stripping and a universal XCFramework explicitly enabled.
3. Build the macOS app with the Release configuration, retaining secure timestamps, Hardened Runtime, and the existing vault/Production entitlements.
4. Validate the app version, build number, core version, optimization mode, both architectures, and signature.
5. In notarization mode, invoke the existing notarization tool, staple and validate the app, then produce the ZIP.
6. If a DMG is requested, preserve the app's existing signature and notarization ticket, generate the DMG, then sign, notarize, staple, and validate the DMG.
7. Record sizes, SHA-256, source state, and log locations.

`--version` is passed to both the Zig core and Xcode's `MARKETING_VERSION` without permanently modifying the project version. The build number is the Git first-parent count of the current commit and is passed to `CURRENT_PROJECT_VERSION`. Official releases should use committed, reviewed source and manage tags according to the [supply-chain version rules](release-supply-chain.md); the script does not create tags or publish automatically.

The script prevents multiple concurrent runs of itself in the same checkout. During a build, do not start another `zig build run` or manual Zig build, because they still overwrite the shared `GhosttyKit.xcframework`. If an abnormal termination leaves a lock directory, first confirm that no build is running, then handle the indicated lock directory; do not blindly delete the lock.

## Check Commands

```sh
./dist/macos/build_release.sh --help
bash -n dist/macos/build_release.sh
python3 test/macos/release-signing-tests.py
```

## Product Name and Generated Resource Gates

The release script checks source names, prepares generated resources, builds the core, verifies generated resources, builds into a new release output directory, verifies the app bundle, and only then proceeds to archive or notarization. `verify_release.py` also independently runs the app-bundle name check; using the ZIP/appcast or DMG packaging tools directly also goes through this gate.

Source, generated resources, and app bundles can be checked separately:

```sh
python3 .github/scripts/check-product-identity.py
python3 dist/macos/prepare_product_resources.py --prefix zig-out
zig build -Demit-macos-app=false -Demit-docs=true
python3 .github/scripts/check-product-identity.py --prefix zig-out
python3 dist/product_identity.py --app /absolute/path/to/Ion.app
python3 test/product-identity-tests.py
python3 test/macos/release-notes-tests.py
```

Resource preparation only removes stale `ghostty.1`/`ghostty.5` man pages and corresponding documentation files from `share/ghostty/doc` and `share/man/man1`, `share/man/man5`; it does not change compatibility resource paths, terminfo, libraries, copyright, or existing signed apps. It rejects app bundle paths and symlinks that escape the resource directory. Existing old apps are not patched in place; local verification should use a new `--build-dir` output directory.

The checks cover Vim/Neovim calling `ion +validate-config`, Sublime/bat `.ion` associations, Fish product descriptions, Ion man page names, app metadata, and original copyright notices. Legacy `.ghostty` extensions, internal syntax scopes, and API and terminal protocol identifiers remain retained.

`release-notes-tests.py` extracts the ReleaseNotes implementation from the production `UpdateViewModel.swift` and runs it together with the existing test file in a temporary Swift package; it does not replace full GUI testing.

### Multilingual Name Checks

The source gate parses `.po` and `.pot` as complete gettext messages, including continuation lines, context, and plural translations; brand detection does not rely on word boundaries and can find concatenated forms in languages that do not use spaces. Original copyright, translator metadata, APIs, compatible terminal names, and private identifiers have explicit retention rules.

The generated-resource and app-bundle gates decode `.mo`, check actual compiled messages, and require every source `.po` to have a corresponding `io.mamahuhu.ion.mo`. Missing, corrupt, or old-product-name directories fail. Compiled locale directories can be checked independently:

```sh
python3 dist/product_identity.py --catalogs /absolute/path/to/locale
```

Ion repository CI generates a temporary `.mo` directory during gettext syntax checks and then runs the above checks, avoiding syntax-only or source-only checks that miss final translations. The checks cover non-Latin concatenation, inflectional endings, multiline messages, context, plurals, copyright/API retention, and missing or corrupt compiled directories.

GitHub-hosted signing setup, required Secrets/Variables and temporary Keychain handling are documented in [GitHub Actions release configuration](github-actions-setup.md). Local notarization may optionally use `ION_NOTARY_KEYCHAIN` and `ION_SIGNING_KEYCHAIN`; absent these overrides, the existing local Keychain behavior is preserved. Submission results and failure logs are saved under the release output `logs/notary/` with private file permissions.
