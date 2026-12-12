# GitHub Releases and online updates

Ion's direct-download macOS, Windows and Android builds share one public GitHub repository's stable releases. The repository is supplied at build time; the Aliyun origin and upstream Ghostty repository are never used as implicit update sources. This change does not publish anything by itself.

## Release contract

Each stable Release `vX.Y.Z` contains:

- `appcast.xml` and its referenced signed macOS ZIP, plus the notarized DMG.
- `Ion-vX.Y.Z-android-universal.apk` and `android.json`: a production-signed APK containing ARM64 and x86_64, with version, certificate and checksum metadata.
- `Ion-vX.Y.Z-windows-x64.zip`, `windows-x64.json`, `windows-x64.sig`.
- `Ion-vX.Y.Z-windows-arm64.zip`, `windows-arm64.json`, `windows-arm64.sig`.
- Recommended Windows installers: `Ion-vX.Y.Z-windows-ARCH-setup.exe`, `windows-ARCH-setup.json`, `windows-ARCH-setup.sig` (x64 and arm64). Installer metadata is RSA-PSS signed and binds the EXE checksum/size to the exact portable payload checksum; it is separate from the online ZIP feed.

Clients read `https://github.com/OWNER/REPO/releases/latest/download/appcast.xml` (macOS) or `windows-ARCH.json` and `windows-ARCH.sig` (Windows). Archives use immutable version-specific `releases/download/vX.Y.Z/...` URLs. Keep released assets and signing keys stable. A preflight rejects reused/non-increasing versions, incompatible build numbers and existing tags pointing at another commit. All assets are cross-validated and accompanied by `SHA256SUMS`. A draft is populated with every platform's validated assets before it is made public and marked latest. Previews are not followed by this stable feed; the existing macOS `auto-update-channel` option does not switch this GitHub feed.

macOS uses Sparkle for checking, signature verification, downloading, installation and restart. `auto-update=off/check/download` retains its existing meaning. Repository and Ed25519 public key are embedded in the signed bundle by `macos/build.nu`, using `ION_UPDATE_REPOSITORY` and `ION_SPARKLE_PUBLIC_KEY`. A build without both a valid repository and a 32-byte Ed25519 public key does not start the updater and shows an explanatory message for manual checks.

Windows has a **More actions → Check for updates** command that opens a non-modal update window. Checking fetches and verifies only metadata; downloading requires a separate click. The application checks once ten seconds after startup by default, without downloading or restarting; **Settings → General → Software updates** can disable this. Development folders without the official inventory skip startup checks. Automatic failures do not interrupt terminal work. There is no recurring polling or automatic installation.

The download view shows a progress bar, percentage, transferred/total MiB and average speed; verification and cache saving have separate indeterminate stages. Closing the window leaves the operation running; **Cancel operation** explicitly cancels checking/downloading. Metadata checks have a 30-second deadline; downloads have a 15-minute overall deadline plus 30-second response-header and idle-read deadlines. The UI provides retry and release-notes/manual-download links. Check/download/preparation errors are logged through the normal application log directory.

Verified ZIPs and signed metadata are cached below the existing profile's `updates/INSTALLATION-HASH/` directory, isolated by installation path. Cache loading verifies the signature, repository, architecture, version, size and SHA-256 again; invalid/obsolete packages are never offered. Selecting **Later / Close**, restarting Ion, or cancelling the application close flow preserves the ready update. Downloading a new package prunes older cache packages. **Restart and update** revalidates the cached package and runs the existing close checks for unsaved settings, sessions and file tasks. It never reconnects SSH automatically or claims to preserve running processes. A fresh temporary helper/handoff copy is created for each attempt, so retry cannot reuse stale ready/proceed/cancel files.

The detached self-contained updater is copied out of the installation directory before launch. The signature URL is pinned to the immutable versioned release named by the metadata, so a change of latest during download cannot pair metadata and signatures from different releases. It independently revalidates metadata and ZIP, checks extraction paths and both managed assemblies' identity/version/repository/public key and executable architecture, then signals readiness before Ion is allowed to exit. Preparation has a five-minute deadline. Only explicit authorization and matching parent process identity allow replacement. The updater waits up to two minutes for Ion to exit, reacquires the original profile lock and revalidates the installation, then renames staged directories on the same volume. It restarts Ion with the original `--data-dir`, waits up to one minute for the loaded UI to acknowledge startup and checks that it stays alive briefly. A failed rename, launch or startup confirmation restores the old directory. Rollback errors retain the original and replacement copies with their paths in the error report. No directory-rename scheme can guarantee automatic recovery from power loss or forced updater termination halfway through a swap; the retained backup is the recovery source in that case. The previous installation is retained in a sibling `.Ion-backup-*` directory after success; remove an identified backup manually after accepting the new version. User settings, connections and vault data under the existing `AppPaths` data directory are not copied, migrated or deleted by the updater. Failure details remain in `%TEMP%/Ion-Update-*/result.txt` and an error dialog names that path.

Windows archives are portable, self-contained distributions. Packaging adds an `ion-installation.json` file inventory. The client and updater reject an installation that has missing files, links or unrelated files, so a shared directory is never replaced accidentally. Raw development publish directories without this marker require a manual ZIP installation. Extract them to a dedicated user-writable directory, not the root of a drive or a folder containing unrelated files. Protected installations such as Program Files are not automatically elevated: the updater fails safely if it cannot stage/rename the directory. Updating all-users/admin installations requires a separately designed elevated installer. An RSA signature authenticates update packages; it does not provide Windows Authenticode reputation/SmartScreen signing.

## Windows installation layout

Use the current-user EXE as the default download and keep the ZIP as the portable alternative. Inno Setup 6 (6.3 or newer architecture identifiers) builds the unsigned traditional installer; no Authenticode certificate is required for compilation. SmartScreen/unknown-publisher warnings and security-policy blocking remain possible. Do not instruct users to disable Windows protections.

The installer uses a fixed, architecture-specific, non-admin root `%LOCALAPPDATA%\Programs\Ion-ARCH`. It owns `unins*` and `ion-user-installation.ini` in that stable root. The exact contents of the signed ZIP, including its inventory and detached updater, live under `app/`. Shortcuts always target `app/Ion.App.exe`. Online updates replace only `app/`, preserving the uninstaller, shortcuts and registration. After a successful online update the helper refreshes the matching HKCU uninstall entry's version only if its registered installation location and marker match. A registry-write failure does not undo an otherwise successful program update; it is recorded in `result.txt`.

Setup/Uninstall checks app/updater mutexes and asks the user to close Ion instead of killing sessions. Installer reinstallation moves the previous payload to `.Ion-setup-backup-TIMESTAMP`, refuses a known newer EXE version, and attempts restoration if installation does not finish. Both setup and online updates retain program backups for recovery; remove an identified backup manually after accepting the new version. Normal uninstall removes the replaceable payload (including files introduced by updates), shortcuts and registration, but retains profile settings, connections, credentials and program backups. As with the online swap, power loss or forced termination during setup replacement may require manual backup recovery.

Installing the EXE alongside an existing ZIP does not delete or move the ZIP. Both retain the existing default data directory `%LOCALAPPDATA%\Ion\Windows`, and the profile lock prevents simultaneous use of that profile. Custom `--data-dir` users should keep passing that path; setup does not copy or migrate profiles. Keep program and data directories separate.

The Windows Actions job builds both installers from the signed ZIPs using the runner's Inno Setup 6 compiler, then smoke-tests x64 installation/reinstallation, installed-layout/registration checks and uninstall with a user-data sentinel. ARM64 installer execution requires native ARM64 acceptance. The merged release validator requires all 17 assets (including Android), verifies installer signatures/checksums/payload binding, and includes them in `SHA256SUMS`.

Existing versions that disabled online updates need one manual installation of an enabled release.

## Android APK distribution

The Android job in the unified workflow calls `.github/workflows/android-release.yml`. The same workflow can be run independently as **Build Android APK** without any Apple or Windows signing configuration. It checks the native toolchain, builds both Android ABIs, runs data unit tests/release lint and signs a universal release APK using the existing Android identity. APK signing is required and is distinct from Apple/Windows signing. Missing production credentials, a wrong signing certificate, debug/QA identity, version mismatch, native ABI/alignment failure or test assets prevent upload.

`versionName` comes from the requested stable version; `versionCode` comes from the preflight commit count. Independent runs can explicitly set a version code, which must exceed versions already installed. The Gradle defaults used by local development remain unchanged. The certificate SHA-256 is pinned in `android/release-certificate.sha256`; changing it requires a deliberate key-migration decision, not an automated regeneration.

The merged validator independently runs `apksigner`, `aapt`, `zipalign` and the native ELF/payload checker against the APK, then checks `android.json` and adds both files to the complete `SHA256SUMS`. Android currently updates through manual APK installation; `android.json` is verification metadata, not a new in-app updater.

A published GitHub Release exposes the `.apk` asset directly for installation on compatible 64-bit Android 9+ devices, subject to the system's installation prompts. Independent Actions artifacts are wrapped in a ZIP by GitHub; extract the APK for testing. AAB bundles are for store distribution and are not required for this direct-download path. No app data is uninstalled or migrated by CI.

See the [Android Actions and signing setup](android-github-actions.md) for the four required Secrets, safe local credential handling and install instructions.

## GitHub Actions configuration

`.github/workflows/release.yml` is manually dispatched with `version=X.Y.Z` and `publish=false` by default. A build-only run performs preflight, builds, signs, notarizes, audits embedded configuration, validates the merged assets and uploads `ion-validated-release` workflow artifacts, but creates no Release. **Notarization still contacts Apple**, so do not run the workflow for a wholly offline check. Setting `publish=true` explicitly enables the final GitHub Release job. No push, PR or tag automatically publishes.

The GitHub-hosted build setup and the complete list of required GitHub Secrets/Variables are in [GitHub Actions release configuration](github-actions-setup.md). The macOS job creates a disposable Keychain and installs the matching Ion Developer ID profile from Secrets. Ubuntu cross-builds the Windows native payloads, then Windows runners publish and audit both application architectures. Local publisher credentials remain separate from contributor/offline checks.

Preserve the existing Sparkle and Windows update signing keys. The Apple certificate, profile and notarization account must agree, and are distinct from update-package signing. Never replace an update key without an explicit installed-client migration plan.

`github.repository` automatically sets the source repository for both clients and packagers. macOS ZIP signatures are verified against the configured public key and embedded bundle metadata before accepting artifacts. Windows publish output is audited for assembly names, version, repository, public key and executable architecture; packaging validates required runtimes, native files, safe file names and signing-key ownership. It refuses to overwrite existing assets or write output inside the publish directory. The final validator checks signatures, checksums, inventory, URLs and version/build agreement across both platforms, even when publication is disabled. Build numbers come from `git rev-list --first-parent --count HEAD`; retain full history and increment commits between releases. Windows assembly/file versions use `X.Y.Z.BUILD` and must fit .NET's numeric version limits. Stable marketing versions must increase; do not publish a lower version as latest.

Local Windows publish example (public configuration only):

```powershell
dotnet publish windows/Ion.App/Ion.App.csproj -c Release -r win-x64 -p:Platform=x64 -p:IonArch=x64 -p:IonReleaseVersion=1.2.3 -p:AssemblyVersion=1.2.3.100 -p:FileVersion=1.2.3.100 -p:IonUpdateRepository=OWNER/REPO -p:IonUpdatePublicKey=BASE64_DER_PUBLIC_KEY -o C:/build/Ion
```

The app's publish target also publishes the updater under `updater/` with the same trusted repository and public key. The ZIP must include that folder and every runtime/native dependency. Use `dist/updates/package_windows.py --help` to package and sign it, then `dist/updates/package_windows_installer.py --help` to build and sign installer metadata from that ZIP with the same key. macOS packaging uses `dist/macos/package_release.py --ed-key-file ... --download-url-prefix https://github.com/OWNER/REPO/releases/download/vX.Y.Z`, with `ION_UPDATE_REPOSITORY=OWNER/REPO`.

For Windows user interaction, installation layout and recovery constraints, see
[Windows installation and updates](windows-installation-and-updates.md).

## Local checks and release acceptance

```sh
python3 test/updates/test_release_assets.py
dotnet run --project test/updates/Ion.UpdateTests.csproj
# Optional interoperability and real Sparkle-tool tests (temporary synthetic fixtures):
ION_DOTNET=/path/to/dotnet python3 test/updates/test_release_assets.py
ION_SPARKLE_GENERATE_APPCAST=/path/to/Sparkle/bin/generate_appcast python3 test/updates/test_sparkle_tool.py
python3 dist/macos/appcast.py self-test
python3 test/macos/release-signing-tests.py
python3 test/product-identity-tests.py
actionlint .github/workflows/release.yml
```

Before distributing an enabled release, test two real versions on macOS and Windows x64/arm64: no update; update available; network failure; metadata-only check; closing the update window during download; explicit cancellation; cache restore across restart; damaged cache; invalid signature/ZIP; cancelled close; active SSH/transfers; successful replacement and restart; data/credentials preserved; locked/read-only installation fails without losing the old app. Also check EXE install/reinstall/uninstall, preserved registration after an online update, active-process refusal, ZIP/EXE coexistence and retained user data. Native UI, code signing, notarization, GitHub redirect/cache behavior and the full Actions pipeline require those platform/online acceptance runs and are not proven by offline tests.

## Public release numbering

The official public version sequence starts at 1.0.0. Release build numbers use
`python3 dist/updates/build_number.py`: the first-parent commit count plus the
checked-in offset in `dist/updates/build-number-offset`. The offset preserves
monotonic build numbers when the official repository starts with a source snapshot.
Do not reset the offset or rewrite published main-branch history. This value is
shared by macOS bundle builds, Windows assemblies and Android version codes.

Earlier pipeline-test desktop packages have a separate repository and higher
marketing versions. They do not automatically migrate to the official channel.
Back up the vault and finish active work before moving distributions. On macOS,
replace the test application with the official app. On Windows, uninstall the
test program while retaining user data, then install the official package; an
in-place lower-version setup is rejected by the downgrade guard. On Android,
a newer production APK can update the existing app when its application ID and
certificate match and its version code increases. See the
[installation guide](installation.md). Verify data continuity with an isolated
backup before relying on any cross-channel migration.
