# Ion Data Paths

Ion's runtime data must be isolated from Ghostty. Ion does not provide Ghostty configuration import, and must not read or write Ghostty's user data directories.

The shared-core paths and environment overrides below apply to macOS and GTK.
Windows and mobile clients use their own storage/settings adapters.

## Native Windows and mobile storage

| Client      | Settings and credentials                                                                                                                                                                           |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Windows     | `%LOCALAPPDATA%\Ion\Windows\settings.json`; `--data-dir` selects an alternate absolute data directory. Vault/trust data and bounded logs stay under that data root; service credentials use DPAPI. |
| iPhone/iPad | App-private settings and encrypted vault files; local private keys/trust and service credentials use device Keychain. Sandbox paths are assigned by iOS.                                           |
| Android     | App-private settings, host metadata and encrypted vault files; saved secrets use Android Keystore-backed encryption. Sandbox paths are assigned by Android.                                        |

Windows does not load the shared `ion/config` file. Neither mobile client provides
a general local shell. See [platform support](platform-support.md) and
[privacy](privacy-policy.md) for sync, backup and removal boundaries.

## Default Locations

| Data          | macOS                                                  | Linux / FreeBSD                                  |
| ------------- | ------------------------------------------------------ | ------------------------------------------------ |
| Configuration | `~/Library/Application Support/io.mamahuhu.ion/config` | `$XDG_CONFIG_HOME/ion/config`                    |
| Cache         | `~/Library/Caches/io.mamahuhu.ion/`                    | `$XDG_CACHE_HOME/ion/`                           |
| Sentry cache  | `~/Library/Caches/io.mamahuhu.ion/sentry`              | `$XDG_CACHE_HOME/ion/sentry`                     |
| Crash         | `$XDG_STATE_HOME/ion/crash/*.ioncrash`                 | `$XDG_STATE_HOME/ion/crash/*.ioncrash`           |
| Themes        | `themes/` under the Ion configuration directory        | `$XDG_CONFIG_HOME/ion/themes/`                   |
| App state     | Isolated by the `io.mamahuhu.ion` Bundle ID            | Isolated by the `io.mamahuhu.ion` application ID |

When XDG environment variables are unset, follow the XDG default directories: configuration in `~/.config`, cache in `~/.cache`, state in `~/.local/state`.

## Environment Variables

- `ION_CONFIG_PATH`: use the specified configuration file instead of the default configuration location. Relative paths are resolved against the current working directory.
- `ION_RESOURCES_DIR`: overrides the Ion resources directory.
- `ION_LOG`: configures Ion log output.

Shell integration receives `ION_RESOURCES_DIR` inside terminals started by Ion. It points only to Ion's bundled resources, not to a user data path.

## Safe Diagnostics Export

Running `ion +diagnostics-report > ion-diagnostics.txt` exports a diagnostics report suitable for submitting to support. The report uses a fixed allowlist and contains only the version, build target, runtime backend, and configuration schema version.

The command does not read or export environment variables, configuration values, terminal content, command history, log body text, usernames, hostnames, file contents, tokens, keys, or other credentials.

## Ghostty Data Boundary

Normal startup, configuration editing, and template creation must not access Ghostty's configuration, cache, or state directories. Ion does not provide a Ghostty configuration importer; users who want to reuse configuration should manually select and copy the supported settings into the Ion configuration file.
