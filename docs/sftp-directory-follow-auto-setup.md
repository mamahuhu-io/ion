# Ion SFTP Automatic Directory Following for New Connections

Applies to: macOS SSH connections using system OpenSSH and supported remote shells. See [platform support](platform-support.md).

## How Automatic Following Works

Connect Here and New Window in the host manager first resolve the effective SSH configuration, then generate a dedicated private configuration override file for ordinary interactive connections. The override file loads the original user and system configuration and sets a temporary RemoteCommand and interactive terminal; the connection still uses the original session's control socket.

On each connection, Bash/Zsh runs a session bootstrap command that hooks the directory callback into the prompt and reports the directory using the connection alias, avoiding rejection when the remote system hostname differs from HostName. The directory is reported as soon as the first prompt appears and keeps updating after each cd. Users do not need to paste commands, and no remote Python is required.

If the first report arrives before the local connection state becomes ready, the panel caches the valid report and navigates after ready; repeated refreshes in the connecting state no longer clear the report. Percent signs, question marks, and hash signs in the original kitty-shell-cwd path retain their literal meaning.

Connect Here captures the target terminal before asynchronously resolving configuration, so switching focus during resolution does not send the connection to another terminal; the operation stops if the target closes or is running a command.

## Configuration and Compatibility

- Bash loads /etc/profile and the first readable user login configuration, falls back to .bashrc when there is no login configuration, then appends the directory callback. It starts interactively with --rcfile, so Bash's login_shell flag differs from an ordinary SSH login, and complex login detection is not covered.
- Both string and array forms of the Bash prompt callback are handled; before Bash 5.1 only the first array item runs, so the callback is appended to the first item to avoid stopping after the first report.
- Zsh uses a session-specific ZDOTDIR to forward the user's .zshenv, .zprofile, .zshrc, and .zlogin in order, then restores the user directory and appends a precmd callback after startup; original files are not overwritten.
- If the user has configured RemoteCommand, it is not overridden and the original startup method is kept; the shell in that command must provide directory reports itself. Forced server commands, tmux, other shells, disabled RCS, and complex startup configurations require their own integration.
- Managed auto-start uses the absolute-path OpenSSH and preserves authentication, port, and proxy settings from the SSH configuration without calling a local custom ssh function. If the remote lacks xterm-ghostty terminfo, it falls back to xterm-256color rather than opening another authenticated connection to install terminfo.
- Automatic following can be disabled with the ION_SFTP_DIRECTORY_FOLLOW=0 environment variable, letting special startup configurations return to the original connection method.

The local override file has mode 600, is stored in the original private session directory with mode 700, and is cleaned up with the session. Remote startup files are kept in a dedicated directory created by mktemp; the interactive shell starts only after the original umask is restored, and the files are cleaned up on exit. Existing user startup files are not modified; forcibly killing the process, power loss, or abnormal server behavior may leave the temporary directory behind.
