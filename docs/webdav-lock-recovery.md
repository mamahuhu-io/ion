# WebDAV Write Lock Diagnosis and Recovery

When Ion reports "WebDAV write locked", another device may be writing remotely, or an interrupted operation may have left a lock. Wait for normal synchronization to finish and retry. While the lock persists, reading and pending-sync reconciliation can continue; do not change directories, recreate the remote vault, clear local pending-sync state, or delete the vault. Unlocking while the server is still processing a request may let a late write overwrite the next update.

Administrators can use the [WebDAV Lock Recovery Tool](../ion-core/scripts/webdav-lock-recovery.py). It depends only on the Python 3 standard library, works over HTTPS, and requires the final WebDAV root URL plus the user directory configured in Ion. For example, if the address is `https://dav.example.test/remote.php/dav/` and the directory is `/Ion Backups/`, pass `https://dav.example.test/remote.php/dav/Ion%20Backups/`. Do not append `IonVault/` or a filename. Production apps use `production`; development candidates use `development`; verify the actual target. Use a WebDAV account with lock query and unlock permission; enter the password interactively in the terminal.

1. **Read-only diagnosis.** Run after verifying the directory and environment. The diagnostic file records the target, lock, ETag, and ciphertext digests, or records that the remote file does not exist; it contains no password, raw lock token, or ciphertext.

   ```sh
   python3 ion-core/scripts/webdav-lock-recovery.py diagnose \
     'https://dav.example.test/remote.php/dav/Ion%20Backups/' \
     --namespace production --username '<WebDAV account>' --snapshot ./ion-lock.json
   ```

2. **Confirm no writes are in flight.** Pause all Ion clients and other writers targeting this directory. Use server-side request tracing, worker draining, or a maintenance window to confirm that the original request completed or was aborted by the server, and verify the current remote version; back up the current ciphertext if a record is needed. A client disconnect, a few minutes passing, or seeing new ciphertext on read-back does not alone prove that the server has no unfinished write. If you cannot confirm, retain the lock.
3. **Unlock the same lock that was diagnosed.** Use the same address, environment, account, and snapshot. The command re-reads and compares state; it stops if the target, lock, version, or ciphertext changed. It sends one UNLOCK to the current namespace, then re-checks that the lock is gone and that the ciphertext and version are unchanged.

   ```sh
   python3 ion-core/scripts/webdav-lock-recovery.py unlock \
     'https://dav.example.test/remote.php/dav/Ion%20Backups/' \
     --namespace production --username '<WebDAV account>' --snapshot ./ion-lock.json \
     --writers-stopped
   ```

4. **Restore one device first.** Let it read back and reconcile the previously unconfirmed write, and confirm that pending-sync state is normal before restoring other devices.

The service must return a recognizable single exclusive directory write lock. If the returned lock root is not this directory, the tool refuses; some servers omit the lock root (for example, Apache), so the tool checks parent directories level by level for visibility and excludes inherited locks. If the lock scope cannot be confirmed, the response is incomplete, account permissions are insufficient, or the service refuses, keep the pause and inspect further with the server's own maintenance tools. If the command reports that it attempted to unlock but cannot verify the result, diagnose again rather than retrying directly. A private CA can be specified for this connection only with `--ca <PEM file>`; the tool does not modify system trust.

Lock scope and unlock semantics are defined in [RFC 4918 §9.11](https://www.rfc-editor.org/rfc/rfc4918.html#section-9.11). Application read-back reconciliation and administrator unlocking are two independent operations.
