# Command-Line SSH Auto-Attach for SFTP

Applies to: macOS local terminals with Ion shell integration and system OpenSSH. See [platform support](platform-support.md).

## Usage

1. Open a new local terminal and make sure it uses Ion's Shell integration; existing windows do not have the new handshake environment, so open a new window or tab.
2. Type `ssh A1` as usual and complete authentication.
3. Click Remote files to open the file panel on the right and confirm it shows A1 and the current login account; browsing, upload, download, and sync use the same existing entry points.
4. Follow terminal is on by default; once remote Bash/Zsh reports a directory, running cd updates the directory.
5. Run exit to leave SSH: within about two seconds the panel becomes read-only; already-accepted batches continue to finish or can be cancelled, and the shared connection closes when done.

## Supported Scope

Auto-attach supports interactive calls with a single host argument, such as ssh A1, ssh example.com, or ssh 192.0.2.1. The argument must consist of ASCII letters, digits, dots, underscores, and hyphens, and cannot begin with a hyphen.

Calls with extra arguments or remote commands, tunnel calls, user@host, piped input, nested remote SSH, and connections configured with RemoteCommand, a non-default SessionType, RequestTTY no, StdinNull, or background login continue to use the original SSH path. command ssh and the absolute path /usr/bin/ssh explicitly bypass auto-attach. A user's own SSH function or alias with the same name may override Shell integration; check with type ssh.

An ordinary SSH session that is already logged in cannot be attached retroactively. When attach fails, no re-authentication happens in the background; the original command still connects normally but without the auto-attached file panel.

## Implementation and Boundaries

- Each macOS terminal gets its own local handshake directory with mode 0700; splitting, creating, or restoring a terminal replaces the inherited attach environment.
- Shell integration records the original PTY and accepts only ordinary interactive SSH requests from the same local PTY; remote SSH environments are skipped.
- The application receives the request through a file event, resolves the final system OpenSSH configuration, then prepares the existing SSHSession, directory callback, and exit script.
- The private request directory is published atomically; input length is limited, and symbolic links and non-regular request files are rejected. The script path is executed only as an argument to /bin/sh, without evaluating terminal text.
- Preparation only resolves configuration and does not authenticate. After the handshake is confirmed, SSH login still completes through the original terminal, and SFTP uses the same control socket; silently falling back to a separate authenticated connection is forbidden.
- The shell waits up to about three seconds for preparation; a cancelled or timed-out request cannot create a leftover session later. Closing the terminal before confirmation cleans up the pending attach session.
- Idle terminals do not continuously scan the directory; the confirmation state is checked briefly only after a request arrives. Closing the terminal or application cleans up the private directory and listening resources.
