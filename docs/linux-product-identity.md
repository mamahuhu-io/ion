# Ion Linux Product Identity

## Release Scope

Ion retains Linux/GTK source and Flatpak/Snap packaging definitions. No validated
Ion Linux binary channel is declared; native GTK and package acceptance are
required before distribution. See [platform support](platform-support.md). These
packaging definitions must use Ion's application identity and store metadata.

## Defined Identifiers

| Item               | Release                   | Debug                           |
| ------------------ | ------------------------- | ------------------------------- |
| GTK Application ID | `io.mamahuhu.ion`         | `io.mamahuhu.ion.Debug`         |
| D-Bus name         | `io.mamahuhu.ion`         | `io.mamahuhu.ion.Debug`         |
| D-Bus object path  | `/io/mamahuhu/ion`        | `/io/mamahuhu/ion/Debug`        |
| desktop ID         | `io.mamahuhu.ion.desktop` | `io.mamahuhu.ion.Debug.desktop` |
| Executable         | `ion`                     | `ion`                           |
| Snap name          | `ion`                     | Not released separately         |
| Flatpak App ID     | `io.mamahuhu.ion`         | `io.mamahuhu.ion.Debug`         |
| gettext domain     | `io.mamahuhu.ion`         | `io.mamahuhu.ion`               |

Internal `libghostty`, `Ghostty*` GObject types, configuration keys, and `GHOSTTY_*` compatibility environment variables are retained for now to reduce upstream sync conflicts. They must not be exposed as desktop, D-Bus, systemd, icon, or store identities.

## Installed Resources

Linux builds install the following Ion resources:

- `bin/ion`
- `share/applications/io.mamahuhu.ion.desktop`
- `share/dbus-1/services/io.mamahuhu.ion.service`
- `share/systemd/user/app-io.mamahuhu.ion.service`
- `share/metainfo/io.mamahuhu.ion.metainfo.xml`
- `share/icons/hicolor/*/apps/io.mamahuhu.ion.png`
- `share/nautilus-python/extensions/ion.py`
- `share/kio/servicemenus/io.mamahuhu.ion.desktop`

Debug builds use the `.Debug` suffix where a unique system identity is required.

## Verification Requirements

A macOS development machine can validate the shared Zig build, generators, and metadata syntax, but does not replace native Linux verification. Before merging to a release branch, complete the following on Linux CI or a Linux host:

1. GTK Debug and Release builds.
2. `desktop-file-validate` and `appstreamcli validate`.
3. D-Bus activation and systemd user service startup.
4. X11 `WM_CLASS` and Wayland application ID checks.
5. Flatpak build, install, launch, and portal permission checks.
6. Snap build, install, launch, and classic confinement checks.
7. Installing and running Ion alongside official Ghostty.
