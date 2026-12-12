# Ion Privacy and Telemetry

Updated: 2026-12-12. Provided by Mamahuhu. For privacy questions, contact
[support@mamahuhu.io](mailto:support@mamahuhu.io). Public policy:
[ion.mamahuhu.io/privacy](https://ion.mamahuhu.io/privacy).

This statement covers macOS, Windows, iPhone/iPad and Android. Local shell,
system OpenSSH, connection sharing, SFTP and diagnostics packaging details apply
to macOS unless explicitly scoped otherwise. Desktop update behavior is described
in the updates section; both mobile clients execute commands on remote servers.

## Windows

Ion stores settings, host trust records and the encrypted SSH vault in its local
application data directory. Saved WebDAV service credentials are protected with
DPAPI for the current Windows user. Normal application logs omit terminal input,
output, shell profile arguments and environment variables; diagnostics are local
and sharing is a separate user choice. Windows SSH uses the in-app native bridge,
not the macOS system-OpenSSH connection-sharing implementation.

## Android

The Android client stores hosts, organization, recent connections and settings
in app-private storage. Without a vault, host metadata is local plaintext;
saved secrets and imported private-key material are protected locally using
Android Keystore-backed encryption. A configured vault and exported vault
backups are encrypted. Optional biometric/device authentication protects local
unlocking; Ion does not receive biometric templates or the device passcode.
Keep the vault password and recovery material independently of device unlock.

SSH sends authentication exchanges and terminal input only to the selected
server; commands execute there. Public-key authentication uses signatures and
does not send the private key. First-use fingerprint confirmation and changed-key
blocking protect host trust. Server operators control their logs and retention.

Optional WebDAV sends encrypted vault data only to the configured HTTPS server.
The service password is encrypted locally using Android Keystore and stays out
of the vault sync payload. Login passwords and key passphrases sync only with
explicit per-host credential sharing. Private keys, local trust records and
terminal history remain device-local. The provider can observe request metadata
such as IP addresses, times and sizes, and controls remote logs and backups.

Clipboard and file import/export are user-initiated. Optional background SSH
connections use a foreground service with a persistent notification; notification
permission, OEM power policies, network changes and process death may interrupt
them. This does not promise background vault sync. Android uses manual signed
APK upgrades and has no in-app update feed.

The app disables Android automatic backup and device transfer for its local
application data. User-exported files and remote copies are separate. Clearing
app data or uninstalling may destroy local keys and data; first export an
encrypted backup and retain its password/recovery material. Keep local-only
private keys separately. Disabling sync or removing the app does not delete
remote vaults, exported files or server logs. Ion cannot recover a lost vault
password or recovery key.

## Optional WebDAV Sync

macOS, Windows, iPhone/iPad and Android can connect to an HTTPS WebDAV service selected
by the user. Sync writes encrypted vault data to the selected directory. Saved
service passwords stay in the local Keychain on Apple devices or DPAPI-protected
storage on Windows or Android Keystore-backed encryption on Android and are
not included in the vault. The provider controls
server logs, backups and retention. Disabling sync stops local data exchange and
does not delete the remote copy. Private key contents and device-specific key
paths are excluded from the sync payload. Share login passwords and key
passphrases only by enabling a connection's credential-sharing option.

## iPhone and iPad

The mobile app stores hosts, groups, tags, favorites, recent connections, and
interface preferences on the device. Imported private keys and local server
trust records are stored in the device Keychain; a configured vault is stored
encrypted. Passwords and key passphrases are saved only when the user chooses
to save them. SSH connections use the in-app SSH library; commands run on the
remote server the user selects, authentication data and terminal input travel
over that SSH connection, and the server operator controls its logs and
retention. Public-key authentication uses signatures and does not send private
key material to the server.

Local network access is used to reach servers the user selects; file access is
limited to the app's own data and files the user chooses to import. Face ID or
device authentication can protect local secrets; Ion does not receive biometric
templates or the device passcode. Copy and paste use the system clipboard when
the user requests it.

## Optional iCloud Sync (Apple Platforms)

iCloud sync is off by default. When enabled, encrypted SSH vault data is stored
in the private CloudKit database of the user's Apple Account and exchanged with
devices connected to the same vault. The synced content includes hosts and
organization information; a connection's login password and key passphrase are
included only when credential sharing is explicitly enabled for that
connection. The sync payload does not include private key contents, local key
paths, server trust records, terminal appearance, or recent connection records.

Deleting a synchronized host can propagate to linked devices. Turning sync off
does not delete the cloud vault, and removing the app does not guarantee removal
of Keychain items, iCloud data, device backups, or remote server logs. iCloud
data and device backups can be managed through Apple's settings; contact support
for help. Apple, SSH servers, and browser or mail apps the user opens process
data under their own terms; Ion does not sell terminal content or credentials.

Ion does not include advertising or usage analytics and does not automatically
upload terminal contents, clipboard contents, credentials, or diagnostic logs
to Mamahuhu. Apple may process platform diagnostics according to device
settings. Information sent voluntarily to support is used to handle the user's
request; do not send passwords or private keys. The in-app privacy statement can
be read offline, and opening the public policy site or sending email is always
the user's choice. This policy will be updated when data handling changes
materially.

## Summary

Ion is a local-first terminal application. By default, Ion does not upload
telemetry, crash reports, logs, diagnostic packages, terminal input, terminal
output, clipboard contents, environment variables, or credentials.

## Local Data

Ion stores the data it needs to run on the local machine:

- Configuration and GUI settings.
- Caches.
- Local crash files.
- Locally generated diagnostic packages.
- Application logs in macOS Unified Logging.

During normal operation, Ion does not read or modify Ghostty's user
configuration, cache, state, or crash directories.

## Terminal Content

Ion does not automatically collect the following as telemetry or diagnostic
data:

- Terminal input, output, screen contents, or scrollback.
- Command history.
- Shell environment variables.
- Clipboard contents.
- SSH keys, private keys, passwords, tokens, cookies, or other credentials.

## SSH Connection Sharing

Connections created by the macOS SSH Host Manager and by automatic command-line
integration use a temporary directory and control socket accessible only to the
current user. Terminal association, connection state, and resolved target
information are kept in the current application process; they are not uploaded
as telemetry or diagnostics and are not persisted across window restoration.

Command-line integration creates a private temporary handshake directory for
each local terminal and briefly stores the originating terminal device name, the
requested host alias, the prepared local script path, and a confirmation marker.
Command output and credentials are not stored. Request files are removed after
confirmation, cancellation, or timeout, and the handshake directory is removed
when the terminal closes or the app exits. When the vault is locked, a supported
SSH alias request initiated by the user can trigger local unlock; files in the
handshake phase contain only fixed status and result values, never
authentication secrets. Cancellation and timeout after entering this flow do not
fall back to plain SSH; an abnormal crash may leave temporary files behind. The
channel does not register sessions from escape sequences in remote output and
does not proactively send handshake information to the remote host.

Network authentication and host-key verification are performed by the system
OpenSSH. Users may create a local encrypted SSH vault that stores managed
connections, organization information, and login passwords or key passphrases
the user explicitly chooses to save; private key file contents are not copied
into the vault, and one-time codes are not stored. The vault, creation backups,
and historical backups are stored encrypted. An optional local unlock key is
stored in a device-specific Keychain item protected by user-presence
authentication and is not synchronized. After the user explicitly enables it,
the system can authenticate through Touch ID or an allowed Mac login password
method; Ion does not receive the system password or biometric information. Old
plain unlock items are removed only after the user explicitly upgrades and
verification succeeds, and the new version does not use old items to bypass
protection when authentication fails. Optional cloud sync is described above.

Addresses, usernames, and key paths needed for a connection may be written
briefly to a session configuration with restricted permissions. Saved passwords
and key passphrases are provided to OpenSSH only through the current session's
local authentication channel and are not written to command arguments, shell
history, or temporary configuration. Plain-text configuration from before a
migration, external files, and backups saved separately by the user do not
disappear automatically; the user can explicitly choose to clean up unchanged
old Ion copies. Locking the vault does not disconnect established connections.
When the user actively creates a connection, OpenSSH's known_hosts or SSH Agent
behavior may still be triggered.

When a terminal is closed or the app exits, Ion requests cleanup of the primary
connections and temporary directories it created. After a managed SSH terminal
command exits, the file panel stops following and rejects new operations;
already accepted scans and tasks may finish or be cancelled by the user, and the
primary connection is cleaned up after the last item ends. Tasks waiting for
overwrite confirmation must be skipped or cancelled and cannot be approved after
exit. The private local connection directory stores terminal exit markers and
startup scripts that contain no content, and is cleaned up with the session.
Status checks update the interface about every two seconds, and new operations
check the exit marker again when accepted.

## SFTP File Services

SFTP file operations run only on the SSH connection and path the user specifies.
File names, directory entries, and file contents are not uploaded as telemetry
or diagnostics and are not written to Ion's application logs. Raw file name
bytes and display text are stored separately, and file operations never build
shell commands from decoded display names.

Uploads first write a unique temporary file in the remote target directory;
downloads first write a unique temporary file in the local target directory.
Only after success is the file committed to the target path, and overwriting an
existing file is refused by default. Tasks with a name conflict wait for user
confirmation by default; the user can explicitly skip all in the current
transfer batch or confirm replacing all in the current transfer batch. The
policy does not apply to other batches, and retries return to per-item
confirmation. Downloads first choose a location in the system picker, and the
queue's overwrite confirmation remains the final write authorization.
Directories, selections, local and remote paths in the queue, and states are
kept only in memory and are not persisted to disk. Terminal directory following
uses the directory reported by the remote shell and matches it by managed SSH
session and host; reports are kept only in memory, with no additional logs or
telemetry. New connections from the host manager or automatic command-line
integration that use remote Bash/Zsh execute a temporary shell bootstrap command
and create a dedicated startup file; user startup files are not modified, the
dedicated temporary directory is cleaned up on normal exit, and a forced
interruption may leave it behind. The private local connection directory also
stores a temporary SSH configuration override file, cleaned up with the session.
The queue continues across hidden panels or window switches; tasks are cancelled
after a confirmed terminal close or app exit. Local file access granted by the
system picker is acquired and released as scanning and task execution require.
Finder drag-and-drop uploads are preflighted in memory and shown for
confirmation; the granted access lasts from preflight through confirmation until
scanning and active transfers for the accepted batch all finish, including
queued items and overwrite decisions, and is released when confirmation is
cancelled or the batch ends, without persistent bookmarks. Retries recheck
conflicts. Cancellation or failure attempts to clean up temporary files; if the
connection is lost, remote temporary files may remain, named
`.ion-upload-UUID.part`.

Pausing a single file keeps the temporary file in the target directory and the
path, attributes, SHA-256 digest, and confirmed offset in memory only; no resume
database or persistent bookmark is saved. Local file access granted by the
system is retained as the task requires during pause and resume waiting. Starting
and continuing a transfer reads the source file in full, verifies the target and
the transferred prefix, and verifies the temporary file in full before commit.
These operations may read additional local files and transfer file contents over
the original SSH connection, but do not send them to other services.
Cancellation and restart delete only temporary files verified to belong to the
task; when verification is impossible or the connection is lost, the files are
retained and the path is shown. A terminal SSH exit cancels paused items;
resuming after the app exits is not supported. Download remnants use the name
`.ion-download-UUID.part`.

Recursive scans and transfers preserve the directory structure and empty
directories and do not follow symbolic links by default. Scan results, paths,
and attributes are kept only in memory; cancellation keeps completed files and
directories and is not a rollback.

One-way directory synchronization first scans both directories the user selects
and builds a difference preview in memory, and writes only after the user
confirms. Optional content comparison reads files in chunks and computes SHA-256
digests in memory; it does not save file copies or digests and does not send
them to other services. Reading increases traffic on the selected SSH
connection. The sync window holds directory access granted by the system picker
during preview and releases it when the window closes or the directory changes
(a scan that is finishing releases after cleanup); queued tasks acquire access
separately under queue rules. Normal sync keeps target-only files; mirror mode
deletes target-only items only after a separate preview and deletion
confirmation, and completed deletions cannot be undone.

Cancelling or timing out a file channel does not proactively end the main SSH
connection. If the server has already committed a rename but the confirmation
response is lost, the service reports that the commit result needs
verification, and the target state must be refreshed before deciding whether to
retry.

When the user opens a text preview or file comparison, Ion reads the remote file
through the selected SSH connection with a size limit; comparison also reads the
corresponding file in the selected local directory. Each side is limited to
2 MiB. Text, digests, and display results are kept only in memory; no preview
cache file is created, nothing is written to logs, and nothing is sent to other
services. Contents are released when the window closes. Preview does not modify
files and does not execute scripts or HTML. Loaded text is placed on the system
clipboard only when the user clicks Copy text; Download remote uses the existing
picker and transfer authorization flow and writes separately to the destination
the user selects.

The duplicate-name prompt reads only file attributes from both sides to display
size and modification time and does not read full contents for the prompt.
Conflict snapshots and "handle later" state are kept only in memory; no
application logs, telemetry, or persisted overwrite preferences are added.
Overwrite and skip follow the user's explicit choice within the current batch
scope.

## Crash Reports

Crash reports are saved locally by default. Crash files may contain stacks,
paths, commands, memory fragments, or runtime context, so they are not uploaded
automatically and are not included in diagnostic packages automatically.

Uploading a crash report requires explicit user confirmation. By default, Ion
uses local crash files and internally archived dSYMs for manual symbolication.

## Logs

The macOS app uses Unified Logging by default. Ion does not automatically export
or upload log contents.

If log export is offered in the future, it must be triggered by the user and
must show the contents before generating the export. The export flow must
exclude terminal contents, environment variables, clipboard contents, and
credentials by default, and must redact paths, usernames, host names, and
token-like fields.

## Diagnostic Packages

Users can generate a diagnostic package manually:

```sh
python3 dist/macos/diagnostics.py create macos/build/Release/Ion.app --preview
```

The diagnostic package uses a fixed allowlist and includes only the product
version, build information, redacted paths, metadata about Ion's data
directories, the list of crash file names, and the allowlisted output of
`ion +diagnostics-report`. The package does not include log contents,
configuration contents, crash contents, terminal contents, environment
variables, clipboard contents, or credentials.

Delete local diagnostic packages:

```sh
python3 dist/macos/diagnostics.py purge
```

## Automatic Updates

Official direct-download macOS and Windows builds use the Ion GitHub repository embedded at build time and GitHub's download CDN. macOS uses Sparkle; Windows checks version metadata once after launch by default; this can be disabled in Settings. Downloading and restarting to install require confirmation. Requests contain standard network information and do not upload terminal content, connections, credentials or vault data. Unconfigured development builds cannot update online. Ion does not access Ghostty's update service. See [release setup](github-release-updates.md).

## AI Features

Ion does not enable AI features by default. Any AI feature must:

- Be off by default.
- Send content only after the user explicitly opts in.
- Show the scope of what will be sent before sending.
- Not send terminal history, environment variables, clipboard contents, keys,
  tokens, or private file contents by default.
- Support disabling per workspace or per session.

## Deletion

Users can delete local Ion diagnostic packages, crash files, caches, and
configuration. Deleting configuration causes Ion to restore default settings.
After crash reports and diagnostic packages are deleted, Ion keeps no remote
copies unless the user previously uploaded them to a support channel.
