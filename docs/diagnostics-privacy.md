# Ion Diagnostics and Privacy

For complete user privacy and telemetry boundaries see [Ion Privacy and Telemetry](./privacy-policy.md). For the logging policy see [Ion Logging Policy](./logging-policy.md). For the crash symbolication process see [Ion Crash and Symbolication Process](./crash-symbolication.md).

## Default Policy

Ion does not upload diagnostics, logs, crashes, terminal content, or telemetry data by default. Crash reports are stored only locally by default. Any upload capability must require explicit user confirmation before implementation and show what will be included.

## Diagnostics Bundle

Local diagnostics bundles are generated using a fixed allowlist:

```sh
python3 dist/macos/diagnostics.py create macos/build/Release/Ion.app --preview
```

Default output directory:

```text
~/Library/Caches/io.mamahuhu.ion/diagnostics/
```

The diagnostics bundle contains:

- `PRIVACY.txt`: the diagnostics bundle privacy notice.
- `manifest.json`: product version, Bundle ID, build number, redacted Ion data paths, directory existence, directory file counts, total directory sizes, and crash file name lists.
- `diagnostics-report.txt`: the safe allowlist output of `ion +diagnostics-report`.

The diagnostics bundle does not contain:

- Terminal input, output, screen content, or command history.
- Clipboard content.
- Environment variables.
- Configuration file content or configuration values.
- Log body text.
- Crash report body text, minidumps, or thread memory.
- SSH keys, tokens, passwords, private keys, or other credentials.
- Usernames, hostnames, or unredacted home paths.

After generation, preview the zip contents:

```sh
python3 dist/macos/diagnostics.py preview <diagnostics.zip>
```

Delete a locally generated diagnostics bundle:

```sh
python3 dist/macos/diagnostics.py purge
```

## Crash Data

Crash report path:

```text
$XDG_STATE_HOME/ion/crash/*.ioncrash
```

When `XDG_STATE_HOME` is unset, use:

```text
~/.local/state/ion/crash/*.ioncrash
```

Crash reports may contain stack memory, paths, commands, or other runtime data. The diagnostics bundle therefore lists only crash file names, sizes, and modification times, and does not include crash file body text. Uploading crash reports requires separate user confirmation.

## Logs

macOS uses Unified Logging by default, with the Ion Bundle ID as the subsystem:

```sh
log stream --level info --predicate 'subsystem == "io.mamahuhu.ion"'
```

The diagnostics bundle does not export Unified Logging text. If log export is implemented, it must first provide content preview and sensitive-data redaction, and exclude terminal content, environment variables, clipboard, and credentials by default.
