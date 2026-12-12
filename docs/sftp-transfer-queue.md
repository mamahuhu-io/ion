# Ion SFTP Transfer Queue and Remote File Operations

Applies to: macOS SFTP transfer queue and remote file operations. See [platform support](platform-support.md).

## Structure

SFTPTransferQueue is the application-shared main-thread state model. Each task stores the session UUID, terminal UUID, captured raw remote path, local URL, operation kind, attempt UUID, overwrite policy, progress, status, and error. At most two tasks execute at once, dispatched round-robin per session; active task capacity is 10,000 items with a hard cap of 20,000 retained metadata entries. Ordinary completed history uses a soft limit of 200 files and is reclaimed as complete batches on the next intake; active or result-pending-verification batches are not split. One file selection corresponds to an SFTPTransferBatch, accepted or rejected as a whole. A recursive batch adds directories, files, and result reports incrementally during scanning, with children waiting for their parent directory to finish; the scan itself registers session activity, can be cancelled, and keeps an incomplete marker on failure.

SFTPActivityRegistry separately tracks unfinished file tasks and cancellation callbacks; window, tab, split, and application close use it to decide whether to show a close prompt. When SSHSessionManager releases or detects a dropped connection, it cancels that session's tasks. The association key is the session and terminal UUID, not the host alias, and does not depend on whether the panel is visible.

SFTPFileService provides a test boundary, while the production implementation remains SFTPClient. Browsing and each task create their own client, and closing a file channel does not request exiting the master connection. Cancelling an executing task first enters Cancelling, releasing the concurrency slot only after the channel closes and cleanup returns, preventing repeated cancellation from exceeding the concurrency limit. UI progress is throttled by monotonic time to about 10 updates per second per task, with no throttling during the commit stage.

## States

| State               | Behavior                                                                                                                                                 |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Queued              | Waiting for a limited concurrency slot; cancellable; not yet written to the target                                                                       |
| Running             | Prechecking or executing; shows transferred bytes and total bytes                                                                                        |
| Pausing             | Waiting for the current read/write to finish and the channel to close; still holds the slot temporarily                                                  |
| Paused              | Keeps the temporary file and in-memory record; does not hold an execution slot and is not counted as complete; supports Resume / Restart… / Cancel       |
| Cancelling          | Cancellation requested; still holds the slot until the actual channel exits                                                                              |
| Confirm replacement | Target found to exist; closes the precheck channel and asks Replace / Skip / Later directly in the relevant foreground window while other tasks continue |
| Completed           | Commit completed; only marks the affected remote directories, and the panel updates silently per policy                                                  |
| Failed              | Clear failure; manual Retry from the start                                                                                                               |
| Cancelled           | Safely cancelled; manual Retry from the start; remote temporary files may remain                                                                         |
| Skipped             | User chose to keep the existing target, per item or for the whole batch; no bulk retry                                                                   |
| Verified            | Verification record manually confirmed within the batch; not automatically turned into success or a retryable item                                       |
| Check destination   | Remote modification may have completed but was not confirmed; direct Retry is forbidden until verified                                                   |

Prechecks cannot eliminate races: an operation without overwrite authorization still refuses a same-name target at final commit. Retry resets the overwrite policy; the user must reconfirm each replacement. Remote overwrite depends on posix-rename@openssh.com, and a missing extension does not delete the target as a fallback.

Directory refresh is tracked by task attempt and batch status changes. Downloads and local operations do not trigger remote list updates; failures, cancellations, and result-pending-verification outcomes of uploads and remote modifications also trigger checks of the relevant directories. Active batches are rate-limited, with a check added after the batch and scan finish.

Batch byte progress counts only items that need transfer; Keep/Skip scan reports and skipped tasks do not count toward total transferred bytes but remain in the result counts. Normal skips do not prevent a batch from showing Completed; failed, cancelled, pending-verification, or unfinished tasks are not counted as successfully completed. 100% of bytes does not mean the commit or the whole batch necessarily succeeded.

Task checkboxes select only cancellable tasks and work with Cancel selected. They appear for queued, running, and overwrite-confirmation-waiting states and are hidden otherwise; stale selections are cleared automatically when state changes. The bulk cancel button uses the same eligibility check and is limited to the current connection filter scope, so completed tasks are not treated as actionable selections.

## Directory Sync Batches

A sync preview is accepted as a whole plan, with Keep/Skip also retained as result rows. Batches are labeled Directory synchronization or Mirror synchronization; updates are authorized by the confirmed preview, and the ordinary bulk overwrite policy does not extend its scope. The source/target is checked before dispatching each item and before each file commit, and an expired plan fails; retries still re-check the original plan and do not force an overwrite of new changes.

Mirror deletion requires separate confirmation and starts only after all copies complete or are verified; a failed, cancelled, skipped, or pending-verification copy blocks deletion. Deletions run serially deepest-path-first, and any failure blocks subsequent deletions. Local deletes use relative operations from an opened parent directory, and remote directories are deleted only when empty.

A sync batch summary separately counts additions, updates, deletes, and unchanged items. Files hides Unchanged items by default and shows the currently visible count; after expanding the batch under All files, use the Show unchanged items (N) toggle to view all planned results. Unchanged items show Unchanged; genuinely skipped items continue to show Skipped with a reason, and failed, active, and pending-verification items remain visible. Scan records normally skipped during sync (such as .DS_Store excluded by hidden rules) are listed separately under Skipped items (N), keep their reason, and are not counted in Files.

The sync list uses compact rows: the top of the batch stores and shows the actual comparison method and both directories, while rows use relative paths, a single icon, and status. Each item's detail arrow shows the full path, complete result explanation, and historical progress, and the path can be selected and copied. Active bytes/speed/time remaining continue to be shown; errors and pending actions are not hidden by collapsing details. Standalone tasks keep the connection and target location; non-sync batches without a reliable relative root fall back to full paths.

## Basic File Operations

Creating a directory validates the input as a single component; rename runs a non-overwriting rename after the user confirms the name and directory; delete clearly shows the host and target and calls only REMOVE or RMDIR without recursion. All operations preserve the original name bytes and do not concatenate shell commands.

Cancellation, timeout, disconnection, or malformed responses for create, rename, and delete RPCs may occur after the server-side modification completes and are handled as Check destination; even if the user clicks cancel, Ion does not claim the remote side necessarily rolled back. An uncertain transfer commit reports the same kind of error.

Task records and local access permissions exist only in memory. Security-scoped access is acquired when scanning the current source/target and when actually dispatching a task, and is released when the channel closes; ordinary overwrite waits can be released; paused or resume-record-holding overwrite waits are retained until cancellation or completion; queued tasks store only the authorization URL and reacquire it on dispatch, and multi-file downloads use the user-selected parent directory authorization. The close prompt allows keeping the terminal and waiting for completion; confirming close cancels the corresponding session tasks, and background connections detached from the terminal are not offered.

## Terminal SSH Exit and Cleanup

After the terminal's SSH command exits, new enqueuing, recursive scanning, sync execution, retry, and replace are disabled for that session UUID. The check uses a local exit marker in the private session directory, and session copies held by old pickers or sync previews are also restricted. Scans and tasks already accepted retain execution eligibility; an overwrite wait does not automatically gain write permission and can be skipped or cancelled. After the last active item finishes, the session manager closes the master connection. Closing the terminal window or exiting the application still follows the cancellation policy.

## Single-File Pause and Resume

Uploads and downloads pause at a chunk boundary after the write is confirmed; closing the file channel releases the execution slot, while the original SSH master connection and local access are retained for the unfinished task. Resume uses a new file channel and the original session UUID, fully validates the source file and retained prefix, checks for target changes, and resets the ordinary overwrite permission; re-queuing does not double-count progress. The validation stage shows no transfer speed or ETA, and the commit stage cannot be paused. When the server lacks the metadata required for safe validation, the transfer runs from the start and pausing during execution is disabled; when the commit result is uncertain, Resume and Retry remain forbidden.

A paused item is an unfinished task and blocks mirror deletion and batch success. Terminal SSH exit cancels paused items and queued resumes; accepted tasks already executing follow the cleanup rules. Cancel / Restart cleans up only temporary files verified by identity and prefix, and keeps and shows the path when verification is impossible. Exiting the application does not save resume records.

Ordinary same-name files are prompted directly through a shared coordinator; wait attributes are stored in memory and validated by task attempt ID to decide whether they are still valid. Later only defers prompts within the same batch, and the panel and Transfers keep the Resolve now… entry; batch reuse does not override the per-item authorization of a paused resume. See [Same-Name Handling](sftp-conflict-resolution.md).
