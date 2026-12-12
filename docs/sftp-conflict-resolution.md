# Direct Handling of Same-Name Files in SFTP

Applies to: macOS SFTP upload/download conflict handling. See [platform support](platform-support.md).

## How It Works

When a regular upload, download, or drag-and-drop upload finds that the target exists, it asks directly in the foreground window showing the relevant task; there is no need to first open the transfer batch and expand Files.

The prompt shows the target file name, upload or download direction, SSH host, the source file to transfer, and the existing target's size and modification time. The full local/remote path can be expanded and selected for copying. If attribute collection fails, it shows unavailable, does not claim the contents are the same based on name, size, or time, and does not read the full file contents for the prompt.

- **Replace remote file / Replace local file**: Clearly states which side is overwritten; this click is the overwrite authorization and does not repeat the same confirmation again.
- **Skip this file**: Keeps the existing target and skips this item.
- **Later**: Keeps waiting while other non-conflicting files continue; the prompt is not repeatedly shown automatically for this batch. The file panel and Transfers show the waiting count and Resolve now… so you can process them proactively.
- **Use this choice for remaining conflicts in this batch**: Off by default; when enabled, the button clearly becomes Replace all in this batch / Skip all in this batch, affecting only same-name files already present or later discovered in the current batch. It does not become a global preference and does not apply to another batch or connection. During a recursive scan the prompt count may keep increasing.

Cancelling the whole batch still uses Cancel batch in Transfers and keeps completed files; Later is not the same as skip or cancel. When a folder or symbolic link conflicts with a regular file, direct overwrite is not offered; the prompt asks you to skip and check the target first.

## Prompt and Window Rules

Only one prompt window is shown per queue at a time, attached to a visible window currently showing the relevant connection in the foreground. Batch details and the file panel use the same coordinator and do not ask twice. Background tasks do not actively activate the application or bring other windows to the front; the prompt waits until you return to the relevant window. If another picker or dialog is already open, it waits to prevent stacking.

Closing or hiding the panel, or choosing Later, keeps the wait; continue later through Resolve now…. When the task is handled in another window, cancelled, or cleared, the old prompt becomes invalid and can no longer authorize writes. After the original SSH session exits, overwriting is not possible, but you can still skip or cancel items to finish cleanup.

A paused resume involves old temporary data, does not accept batch overwrite permission, and still requires per-item confirmation. Retry re-checks conflicts, and batch overwrite choices reset per existing rules. Directory sync does not enter the ordinary same-name prompt and continues to honor the user-confirmed difference preview; an expired preview must be regenerated, and “replace all” cannot bypass validation.

## Implementation Boundaries

The queue records an attribute snapshot when a conflict is detected; the coordinator isolates display and decisions by task ID, attempt ID, session UUID, and batch. Waiting for confirmation does not occupy a transfer execution slot. Overwrites continue to reuse the unique temporary file, target check, and final commit rules; the prompt's attributes are not a file lock and do not eliminate concurrent-modification races. An uncertain commit response still requires Check destination.

Attribute snapshots and later-processing markers are kept only in memory, with no extra credentials or persistent settings recorded. No keep-both, auto-rename, content comparison, or automatic overwrite default is added.
