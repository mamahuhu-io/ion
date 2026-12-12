# Ion SFTP File Service

Applies to: macOS SFTP service using system OpenSSH. See [platform support](platform-support.md).

## Scope

On macOS, SFTPClient reuses the authenticated system OpenSSH master connection from SSHSession and opens an independent SFTP channel for file services. The directory panel, transfer queue, overwrite confirmation, and file operations are described in [Transfer Queue](sftp-transfer-queue.md).

The protocol is SFTP v3. SSH authentication, host verification, keys, and jump hosts continue to be managed by system OpenSSH. The client does not parse interactive sftp text output, does not write file operations to the terminal, and does not store credentials.

## Interface

| Method                              | Behavior                                                                                   |
| ----------------------------------- | ------------------------------------------------------------------------------------------ |
| connect and close                   | Opens and closes an independent file channel                                               |
| realPath                            | Resolves a remote path; the initial directory is available via realPath(".")               |
| attributes                          | Uses LSTAT by default to preserve symbolic-link identity; STAT can optionally follow links |
| openDirectory and nextPage          | Reads directory pages on demand, avoiding accumulation of an entire large directory        |
| listDirectory                       | Convenience directory listing with a total entry limit                                     |
| read                                | Range reads of up to 32 KiB per call, supporting 64-bit offsets and returning nil at EOF   |
| createDirectory                     | Creates a directory with default permissions 0755, optionally specifying permission bits   |
| removeFile and removeEmptyDirectory | Deletes a file or empty directory                                                          |
| rename                              | Forbids overwrite by default; atomic replacement can be explicitly requested               |
| upload and download                 | Chunked transfer reporting byte count, total size, and transfer stage                      |

Callers obtain the current terminal's session record through SSHSessionManager, then create a file client. The panel's directory service can reuse one client; each transfer that needs independent cancellation should open its own client. These clients still share the original underlying SSH connection.

```swift
let client = try await SFTPClient.connect(session: session)
do {
    let home = try await client.realPath(SFTPPath("."))
    let directory = try await client.openDirectory(home)
    while let page = try await directory.nextPage() {
        // Use each entry's original filename bytes for subsequent operations.
        _ = page
    }
    await client.close()
} catch {
    await client.close()
    throw error
}
```

Raw paths use SFTPPath.bytes; display text is for presentation only. When a name is invalid UTF-8, escaped bytes are shown without losing the operation's identity. Unverified path separators, null bytes, and directory traversal components in directory entries cannot be used as appending filename components.

## Transfer and Overwrite Semantics

Uploads first create a unique .ion-upload-UUID.part file in the target's directory, using exclusive creation to avoid temporary-file collisions. After chunked writes complete, the source file check passes, and the handle is closed, the upload commits the rename. When the server supports the fsync extension, uploads also request that the remote file be flushed.

By default it uses the SFTP v3 rename that forbids overwrite; even if the target is created by another operation during the transfer, a protocol-compliant server should reject the commit. Explicitly specifying replace requires the posix-rename@openssh.com extension; without it, replacement is refused and the original file is not deleted first. Newly uploaded files have permissions 0600, and Ion does not copy ownership, timestamps, or existing target permissions.

Downloads first write an exclusively created temporary file in the same local directory. By default they commit with a hard link, atomically refusing an existing target; with explicit replace they use a same-directory rename. Partial content is not written to the final target before success. If the local file system does not support the required commit operation, Ion returns an error and keeps the original target.

The source file check compares the size and modification time of the opened handle, and the remote side uses FSTAT to avoid misjudging a path switch. SFTP v3 timestamps are second-resolution, so this check is not equivalent to locking the source file or creating a consistent snapshot.

Progress has three stages: transferring, committing, and completed. Zero-byte files also reach the completion stage, so success cannot be judged by transferred byte count alone.

## Timeout and Cancellation Boundaries

Each request has a timeout, 10 seconds by default, configurable to more than 0 and no more than 300 seconds. Cancelling or timing out an in-progress request closes that SFTP client and ends all its pending requests; other independent file clients and the SSH terminal are unaffected by the active cleanup. When the underlying network connection actually drops, all its channels drop.

When cancellation is detected at a chunk boundary, the service tries to close the handle and delete the temporary file. If the file channel is already closed or the network is already lost, remote temporary files may remain; local download temporary files are cleaned up where possible. Ion does not automatically open another connection to delete remote leftovers, avoiding an implicit extension of cleanup into a new session operation.

When the server completes the commit but the response is lost, the client returns commitUncertain with the target path. Callers should refresh or verify the target before deciding whether to retry, and must not automatically treat such errors as uncommitted.

## Resource Limits

- Single inbound and outbound messages are capped at 1 MiB as a client resource policy.
- Each connection allows at most 16 pending requests; exceeding the limit returns tooManyRequests.
- File chunks and range reads are at most 32 KiB; entire files are not loaded into memory.
- A single NAME message contains at most 10000 entries, and a handle is at most 256 bytes.
- listDirectory defaults to at most 10000 entries and can be configured up to 100000; larger directories use the paged interface.
- A single directory cursor does not accept concurrent page reads; callers should consume pages sequentially and close promptly.

Unknown request IDs, unexpected response types, invalid fields, and over-limit messages close the file channel. Request IDs correspond to their own results, so out-of-order server replies are allowed. Releasing the client also releases its read tasks and file channel.

## Protocol References

- [OpenSSH specifications](https://www.openssh.org/specs.html)
- [SFTP v3 draft](https://www.ietf.org/archive/id/draft-ietf-secsh-filexfer-02.txt)
- [OpenSSH extension protocols](https://github.com/openssh/openssh-portable/blob/master/PROTOCOL)
