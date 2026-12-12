# Ion SSH Connection Sharing

Applies to: macOS SSH Host Manager and system OpenSSH connection sharing. See [platform support](platform-support.md).

## Usage

Select a host in the macOS SSH Host Manager and connect with Connect Here or New
Window. Ion assigns each connection its own OpenSSH control socket and
associates it with the corresponding terminal. If the current terminal is
running a command or already has a managed connection, use a new window to
avoid sending SSH commands to another program. The Managed Connections area of
the Host Manager shows the underlying connection status.

Connection states are connecting, available, disconnected, and unavailable.
After you enter an SSH command, Ion uses the system OpenSSH to check the control
connection and shows Connection available only after reuse is confirmed. This
status means the underlying authenticated connection is available; it does not
mean the terminal is currently at a remote shell.

Plain manual SSH sessions are not registered automatically. Existing
connections without sharing enabled must be re-established before attached file
channels can use them. The Remote files panel uses connection sharing; see
[File panel documentation](sftp-browser.md) for usage and limitations.

## Connections and cleanup

Each session uses its own private temporary directory and socket; multiple
connections to the same host are not automatically merged by alias. Ion uses an
explicit `-S` to specify the socket. This option takes precedence over
ControlPath in shell integration, so terminfo installation and terminal
channels use the same master connection.

The master connection uses ControlMaster=auto and ControlPersist=60s. After the
terminal channel ends normally, the underlying connection is retained for up to
60 seconds while no channels are active; closing the terminal view or quitting
the app requests termination of the master connection that Ion created and
cleans up the private directory. Closing an SFTP channel terminates only that
attached process and does not request termination of the master connection.
Directories left behind when the app is force-killed are not cleaned up
automatically.

If the socket still cannot be found after three minutes, the status shows
unavailable; if authentication completes later, subsequent checks can still
recover to available. Do not infer session ownership from window titles, remote
output, or process names.

## Attached channel constraints

SSHMultiplexTransport provides an independent SFTP subsystem channel. It checks
the master connection first, sets a ProxyCommand that forbids network fallback
at startup, and disables new authentication and jump-host fallback. Thus even if
the socket disappears immediately after the check, no new connection is
silently established.

OpenSSH continues to handle user configuration, keys, agent, host verification,
and ProxyJump. SFTP uses only the original SSH login identity; sudo, su, and
nested SSH in the terminal do not change the file channel identity. The server
must have SFTP enabled and allow terminal and SFTP channels at the same time.

## SFTP file service

The SFTP file service provides independently callable paged directory listings,
attributes, range reads, and upload/download. See
[SFTP file service documentation](sftp-file-services.md) for usage and
cancellation boundaries. Task queue, overwrite, and close policies are described
in [Queue documentation](sftp-transfer-queue.md).
