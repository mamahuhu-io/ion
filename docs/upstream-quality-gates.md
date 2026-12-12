# Ion Upstream Synchronization and Quality Gates

## Goals

Ion must be able to continuously synchronize Ghostty upstream fixes while protecting Ion's product identity, data isolation, release pipeline, diagnostic privacy, and configuration visualization.

Do not merge into `master` before synchronization is complete unless the minimum gates in this document have an explicit pass, defer, or block conclusion.

## Synchronization Cadence

- Regular synchronization: once a month, prioritizing Ghostty stable tags.
- Security fixes: synchronize whenever an upstream security fix or critical compatibility fix is found.
- Pre-release synchronization: before a release candidate, perform a simulated synchronization or confirm the current baseline is still acceptable.

Synchronization branch naming:

```sh
chore/sync-ghostty-<version-or-date>
```

Examples:

```sh
chore/sync-ghostty-v1.3.2
chore/sync-ghostty-<date>
```

## Synchronization Workflow

```sh
git status --short
git remote -v
git fetch upstream --tags --prune
git checkout -b chore/sync-ghostty-<version-or-date>
git merge --no-ff <upstream-tag-or-commit>
```

If conflicts occur, record:

- The conflicting files.
- Whether the conflict is in Ion's product layer.
- Whether it touches VT, renderer, font, PTY, termio, or terminal state.
- The reason for choosing upstream, choosing Ion, or merging manually.
- Targeted tests that must be re-run.

Once Ion history is shared, do not rebase `master`. Use merge for all synchronization to preserve upstream synchronization nodes and conflict resolution records.

## Ion Patch Risk Areas

Review the following after every synchronization:

| Area | Risk | Review action |
| --- | --- | --- |
| Product identity | Reverting to Ghostty names, Bundle ID, URL scheme, menu, or About text | Scan user-visible strings and Info.plist |
| Data paths | Accidentally reading or writing Ghostty config, cache, state, or crash directories | Run the data isolation smoke test |
| GUI settings | GUI saves corrupting the main config, unknown entries, or comments | Run settings save/reload tests |
| Release updates | Accessing the Ghostty feed, wrong Sparkle key, auto-update enabled by default | Run appcast validation and packet capture |
| Crash/diagnostics/privacy | Automatic upload; diagnostic bundles containing sensitive content | Generate a diagnostic bundle and inspect its contents |
| macOS app shell | Entitlements, Services, Dock plugin, App Intents regression | macOS UI smoke test |

Core terminal areas follow upstream by default unless Ion has a clear product reason:

- VT parser
- renderer
- font
- PTY
- terminal state
- termio

Modifying these areas requires recording the reason, risk, and targeted tests.

## Minimum Quality Gates

### Code and Builds

```sh
zig build -Demit-macos-app=false
zig build test -Dtest-filter=<changed-area>
```

If synchronization touches the shared core, configuration, or platform layer, also run:

```sh
zig build test
```

macOS app build:

```sh
zig build -Demit-macos-app=false
macos/build.nu --configuration Debug --action build
macos/build.nu --configuration ReleaseLocal --action build
```

The internal project and scheme names remain `Ghostty`; the actual product is `Ion.app`. `ReleaseLocal` is for local build verification; official `Release` requires release signing preflight. Follow [macOS Release Guide](./macos-release-script.md).

Official Release artifact verification:

```sh
python3 dist/macos/verify_release.py macos/build/Release/Ion.app
```

Diagnostic bundle verification:

```sh
python3 dist/macos/diagnostics.py create macos/build/Release/Ion.app --preview
```

### Release and Updates

```sh
python3 dist/macos/appcast.py self-test
python3 dist/macos/package_release.py macos/build/Release/Ion.app --channel stable --keep-temp
```

If generating a DMG:

```sh
python3 dist/macos/package_dmg.py macos/build/Release/Ion.app --output /tmp/Ion-rc.dmg
```

Before an update service is deployed, automatic updates must remain disabled by default.

## Smoke Test

After synchronization, manually cover at least:

- Launch Ion and create a new window, tab, and split.
- The shell starts normally; input and keybindings work.
- Copy, paste, and paste confirmation.
- GUI settings save, validation, and reload.
- `tmux`.
- `vim` or `nvim`.
- `fzf`.
- SSH to a test host.
- Large output:

  ```sh
  yes | head -n 100000
  ```

- Unicode, emoji, and Nerd Font icons.
- Ion and official Ghostty installed and running on the same machine without affecting each other's configuration.
- Offline startup and startup when the update service is unreachable.

## Performance Baseline

Record manually:

| Metric | Recording method |
| --- | --- |
| Startup to first window | Time locally; record hardware and macOS version |
| Large output throughput | Subjective stutter and completion time for the large-output command in the smoke test |
| Input latency | Continuous typing, long-line editing, and feel in tmux/vim |
| Idle memory | Activity Monitor memory for an idle window |
| Large scrollback memory | Peak memory after large output |

If synchronization causes a clear regression, do not proceed to release unless there is an explicit reason to accept it.

## Upstream Security and Vulnerability Tracking

Minimum requirements:

- Before each synchronization, review Ghostty upstream release notes, commits, and security advisories.
- Watch dependency updates for Zig, Sparkle, Sentry native, font/renderer, and related dependencies.
- For security fixes, record whether they were synchronized, why not, and the risk conclusion.
