# Platform Support

Ion 1.0.0 targets macOS, Windows and Android. This matrix distinguishes their
feature scope from additional source-only platforms. Availability is determined
by the selected release assets. Only artifacts that pass the release checklist
may be advertised as supported downloads.

| Platform        | Source status                                                                                     | Minimum target / architectures                                                        | Packaging and remaining acceptance                                                                                                         |
| --------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| macOS           | Native application with local terminal, settings, SSH host manager, SFTP and encrypted vault sync | macOS 13; Apple Silicon and Intel                                                     | Universal signed/notarized ZIP and DMG tooling; each candidate still needs installation, upgrade and native UI acceptance                  |
| Windows         | Native WinUI application with ConPTY, SSH, SFTP and encrypted vault sync                  | Windows 11; ARM64 and x64                                                             | Build/publish scripts; native acceptance and distribution packaging/signing are release gates. Emulated x64 is not physical x64 acceptance |
| iPhone / iPad   | Preview remote SSH client with host management and optional encrypted vault sync                  | iOS / iPadOS 17; device and simulator targets                                         | Local App Store archive tooling; device testing, distribution validation, TestFlight and review remain separate gates                      |
| Linux / FreeBSD | GTK terminal source inherited from Ghostty, with Ion identity                                     | Supported targets are determined by the checked-out build and system GTK dependencies | No validated Ion binary channel; native GTK and package acceptance required                                                                |
| Android         | Remote SSH client with encrypted vault and HTTPS WebDAV sync                              | Android 9 (API 28); ARM64 and x86_64                                                  | Signed universal APK build/validation workflow; native device and upgrade acceptance required before public distribution                   |

Feature parity is not implied. Android has signed APK build tooling; this does
not establish a public download or store listing. iOS and Android run commands
on a selected SSH server and do not provide a general local shell. The macOS
optional extension interface does not establish support for the same executable
plugins on other platforms.

## Languages

Apple and Windows application interfaces provide English, Simplified Chinese,
Traditional Chinese, Japanese, German, French, Spanish, Brazilian Portuguese,
Korean and Russian. GTK translations are maintained separately in `po/`.
Android currently provides English and Simplified Chinese. Translation
completeness and layout must be checked on the candidate artifact.

New Windows settings follow the operating system's preferred UI languages,
falling back to English when none is supported. Existing saved choices remain
unchanged. Legacy settings files without a `Language` property retain their
previous implicit Simplified Chinese preference; loading does not rewrite them.
Changing a saved language takes effect when the application is reopened.

See [development](../HACKING.md), [Windows](../windows/README.md),
[iOS packaging](../dist/ios/README.md), [Android development](../android/README.md),
and [release checklist](release-checklist.md).
