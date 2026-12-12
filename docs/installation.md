# Installation and updates

Applies to direct-download macOS, Windows and Android packages. iOS distribution
and Linux/FreeBSD source builds have separate requirements; see
[platform support](platform-support.md). Features and release status differ by platform.

## Choose a release

Use the [project Releases page](https://github.com/mamahuhu-io/Ion/releases) and
read the selected version's notes, supported operating systems and known issues.
Only the packages listed for that version are available. An empty Releases page
or a platform without an attachment does not provide an installable binary;
follow the platform build guide instead.

| Platform | Package | Selection |
| --- | --- | --- |
| macOS | `Ion-X.Y.Z-BUILD-universal.dmg` | Universal package for Apple Silicon and Intel |
| Windows | `Ion-vX.Y.Z-windows-ARCH-setup.exe` | Choose `x64` or `arm64` to match Windows System > About > System type |
| Windows portable | `Ion-vX.Y.Z-windows-ARCH.zip` | Same architecture choice; requires a dedicated writable folder |
| Android | `Ion-vX.Y.Z-android-universal.apk` | ARM64 and x86_64; Android 9 or newer |

Download `SHA256SUMS` from the same release. Compare the package's SHA-256 with
its exact filename entry before installation. For example:

```sh
# macOS
shasum -a 256 Ion-X.Y.Z-BUILD-universal.dmg
```

```powershell
# Windows PowerShell
Get-FileHash .\Ion-vX.Y.Z-windows-x64-setup.exe -Algorithm SHA256
```

Checksums detect changed bytes; they do not independently authenticate the
publisher. Confirm the repository and distribution source as well. The Android
release also includes `android.json` with its signing certificate, version and
checksum; the [Android release guide](android-github-actions.md) documents verification.

## macOS

Open the DMG, drag Ion into Applications, then launch it from Applications.
Release notes must identify whether the app and DMG are signed and notarized.
If macOS reports a damaged package or an unexpected publisher, verify the source
and checksum before continuing.

Configured builds use Sparkle for updates. Follow the app's update prompt and
close or finish active terminal/file work before restarting. See
[online updates](github-release-updates.md) for configuration and signing behavior.

## Windows

Run the matching EXE installer for a current-user installation. For a portable
installation, extract the ZIP into a new dedicated writable folder and run
`Ion.App.exe`; keep profile data separate from the program directory.

The current installer is not Authenticode-signed. Windows may show publisher or
reputation prompts even when the release checksum is correct. Signed update
metadata is a separate mechanism and does not remove these prompts.

**More actions > Check for updates** checks metadata first. Downloading and
**Restart and update** require user action. Finish active work before restarting;
running terminal processes are not preserved across an update. For install,
uninstall, user-data and rollback behavior, see
[Windows installation and updates](windows-installation-and-updates.md).

## Android

Transfer the APK to the device and open it. Android may require permission for
that browser or file manager to install apps from that source. Review the
package and publisher before granting permission.

To upgrade, install the newer production APK over the existing app. Android
requires a compatible application ID and signing certificate and a nondecreasing
version code. Keep the existing app installed to retain its data; back up the
vault before upgrading. A debug or QA app can use a different identity and is not
an interchangeable production upgrade. Direct APK updates are manual; no app-store
listing or automatic Android updater is implied.

## Build or report a problem

See [development](../HACKING.md), [Windows](../windows/README.md),
[Android](../android/README.md), and [iOS packaging](../dist/ios/README.md).
For ordinary problems, use the issue tracker associated with your source or
download. Include the version, build, platform and reproducible steps without
credentials or private terminal contents. Report vulnerabilities through the
[private security channel](../SECURITY.md).
