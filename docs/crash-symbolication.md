# Ion Crash and Symbolication Process

Applies to shared-core crash capture and the macOS release/symbolication process.
This does not declare a Sentry crash pipeline for the native Windows or mobile
clients. See [platform support](platform-support.md).

## Default Policy

Ion does not upload crashes by default. The Sentry native SDK is used only to capture crash envelopes and writes them to local `.ioncrash` files through a custom transport.

Local crash path:

```text
$XDG_STATE_HOME/ion/crash/*.ioncrash
```

When `XDG_STATE_HOME` is unset, use:

```text
~/.local/state/ion/crash/*.ioncrash
```

Crash envelopes may contain threads, stacks, paths, commands, memory fragments, or runtime context, so they must not automatically enter diagnostics bundles and must not be uploaded without user confirmation.

## Release Symbol Archive

Every distributable Release build must archive:

- `Ion.app`
- `Ion.app.dSYM`, if Xcode generates it
- Zig artifact dSYMs, e.g. `libghostty.dSYM`, `libghostty-vt.dSYM`, if generated
- `Info.plist`
- release manifest: version, build, channel, commit, bundle id, Team ID
- zip or dmg checksum
- app bundle tree checksum

Suggested archive directory:

```text
dist/artifacts/macos/<version>-<build>-<channel>/
```

This directory should not be committed to git; it may be uploaded to an internal artifact repository or restricted object storage. dSYMs are sensitive troubleshooting material, like crash reports, and access must be limited to release and support personnel.

## Local Symbolication

When a user voluntarily provides an `.ioncrash`:

1. Locate the corresponding Release archive using the release/version/build in `diagnostics-report.txt`, `manifest.json`, or the crash envelope.
2. Confirm that `Ion.app`, dSYMs, commit, and bundle id match the user's version.
3. Unpack the crash in an isolated directory; do not copy crash body text into public issues, PRs, or logs.
4. Symbolicate locally using Apple tools and the corresponding dSYMs.
5. Output an internal troubleshooting summary containing only the necessary stack frames, Ion version, commit, crashing module, and redacted context.

Without a server-side Sentry project, local symbolication is the default process.

## Server-Side Sentry Requirements

Server-side crash upload may be enabled only after the following conditions are met:

- Use a dedicated Ion Sentry project, not the Ghostty project.
- Require explicit user confirmation before upload and show the categories of content to be uploaded.
- Support disabling upload, deleting local diagnostics bundles, and deleting local crash files.
- Make the dSYM upload process traceable by version/build/channel/commit.
- Send network requests only to domains controlled by Ion or a Sentry DSN explicitly configured by Ion.
- Update documentation and the privacy policy in sync.

Server-side Sentry may be deferred, provided Release dSYMs are archived and local `.ioncrash` files can be matched to the corresponding build through a manual process.
