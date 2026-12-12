# Windows installation and updates

Applies to the Windows app on native Windows 11 x64 and ARM64. This
explains the maintained behavior and acceptance procedure; it does not certify
an installer or declare a supported public download.

## Installation and data

The release pipeline builds a current-user EXE installer from the verified
portable ZIP for the same architecture. Separate signed installer metadata binds
the EXE hash to the ZIP hash. Installation uses an architecture-specific user
root without elevation; uninstall metadata is outside the replaceable `app/`
payload. Profile data is separate from program files.

Setup refuses active app/updater processes and known downgrades. Reinstallation
retains a previous program backup and attempts restoration on interrupted setup.
Uninstallation must preserve user data. A portable ZIP requires a dedicated,
writable program directory; Program Files elevation is outside this update flow.

Update-package signatures and Windows Authenticode are separate. The current
EXE flow does not provide Authenticode signing, so Windows trust/reputation
prompts may still appear. See [signing setup](signing-setup.md).

## User interaction

The default startup check requests version metadata only and can be disabled in
General settings. Download and restart require explicit user action. The update
window shows progress, transferred bytes, average speed and verification/cache
states. Closing the window allows the download to continue; Cancel stops it.

Verified ready packages persist across app restarts. Choosing Later or cancelling
application close retains the package. Before installation, the updater verifies
the package again and prepares a fresh handoff directory. It waits for the app's
safe-close handshake; an unexpected parent exit does not authorize replacement.

## Verification and recovery

Metadata, version, architecture, trusted repository and download URLs must agree.
Detached signatures come from the version-specific release. ZIP validation
rejects linked roots, unsafe names, duplicates and case collisions. Deadlines
cover metadata, stalled response bodies and complete downloads; failures and
cancellation clean up temporary files.

The restart preserves the original data directory. A startup acknowledgement and
liveness check detect failed replacements and trigger rollback. Successful
updates refresh only matching current-user uninstall registration; registration
errors are distinct from program-replacement errors.

Backups are retained when recovery needs them. Directory replacement is not
crash-atomic under power loss or forced termination. Program rollback does not
reverse user-data/schema changes made by application code. Report retained
backup locations to the user without uploading private paths or contents.

## Candidate acceptance

Run the portable update and release-asset suites in
[release configuration](github-release-updates.md), then compile and test on
Windows. A portable .NET test or a synthetic compiler output does not prove
WinUI, Inno Setup or an installer ran successfully.

On native x64 and ARM64, verify:

- Fresh install, reinstall, uninstall, active-process refusal, downgrade refusal
  and retained profile/vault data using isolated representative data.
- No update, update available, metadata-only checks and disabled startup checks.
- Slow/failed networking, explicit cancellation and closing the download window.
- Verified-cache restoration, damaged signatures/archives and cancelled app close.
- A real old-to-new upgrade with SSH/file tasks, restart acknowledgement,
  rollback, registration refresh and unchanged user data.
- ZIP/EXE coexistence and recovery from retained backups.

The workflow's x64 installer smoke test complements this checklist; ARM64 needs
its own native execution. Record exact commit, versions, hashes and results with
the candidate. Follow the [release checklist](release-checklist.md) before publishing.
