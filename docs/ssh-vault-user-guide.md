# Ion SSH Vault User Guide

Applies to the macOS personal vault, local authentication, and optional iCloud
sync. iCloud sync is off by default, and enabling it requires a build with
CloudKit authorization. For first use, choose a controlled test server and
confirm the connection method before cleaning up old configuration.

## 1 The three passwords

| Name               | Purpose                                                                     | Where to enter it                                                                        |
| ------------------ | --------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Vault password     | Encrypts and unlocks the managed configuration and credentials saved by Ion | Creating a vault, alternative unlock, restoring a backup                                 |
| SSH login password | Logs in to a remote server                                                  | Login password in host editing, or the SSH authentication prompt                         |
| Mac login password | macOS verifies the local user identity                                      | Only in the system authentication window; it cannot be entered in the SSH password field |

Touch ID is the everyday local authentication method. The vault password and
recovery key remain necessary for moving to another Mac, recovery, and when
local unlock keys become invalid. Debug and release builds on different Macs or
with different app identifiers may use different vaults; do not assume they
have been migrated to each other.

## 2 Creating a vault

1. Open the SSH Host Manager and click Create Vault in the toolbar.
2. Set a vault password of at least 12 characters and confirm it.
3. Click Create Vault and Migrate.
4. Save the displayed recovery key in a reliable place and check I have saved the recovery key.
5. Remove migrated Ion plaintext files is an optional cleanup. Keep the old copy first, verify the connection, then clean up under Legacy plaintext copies.
6. Click Finish. The authentication options in the vault can be edited only after the lock icon is opened.

The recovery key can restore and reset the vault password, but it is not a
configuration file backup. Export an encrypted backup separately. Do not share
passwords or recovery keys; if both are lost, Ion cannot decrypt the vault on
your behalf.

## 3 Configuring username and password login

1. Click New Host and fill in Alias, Host name or IP, User, and Port.
2. Under Authentication, select Password / interactive.
3. To save the password, check Save login password in vault, enter Login password, and save.
4. Double-click the host to connect. The server must allow the corresponding authentication method; the host fingerprint must still be verified on first connection, and MFA must still be entered manually.

When saving is not checked, the SSH login password is entered interactively
during connection authentication. SSH Agent and Private key file are two other
optional methods; the Key passphrase of an encrypted private key differs from
the server login password.

External entries come from external OpenSSH configuration, and their connection
settings are read-only. To save a password here, first preview and import the
entry as an Ion-managed entry through Import / Export; do not rewrite external
configuration from an unknown source directly.

## 4 Enabling Touch ID or Mac login password unlock

1. Unlock the vault and click Vault.
2. Click Enable Local Authentication and complete verification in the macOS system window yourself.
3. Confirm that Local authentication enabled is displayed. If an older plain Keychain unlock item exists, this action explicitly upgrades it.
4. After you click Lock Vault, the toolbar shows Unlock Vault; clicking it requests unlock directly.

The system determines which authentication methods are available. When Touch ID
is available, the fingerprint can be used; when the system offers a password
entry, the Mac login password can be used. Ion does not read system passwords or
fingerprint data. The local unlock key is stored only in a protected Keychain
item on this Mac and is not included in exported backups or cloud sync.

Disable Local Authentication removes the corresponding local unlock item but
does not disconnect existing connections or immediately force the current vault
to lock. After manually locking the vault, unlock with the vault password; local
authentication can still be enabled again later.

## 5 Connecting directly from the terminal

After updating Ion, quit any running Ion instance and open a new terminal so the
shell loads the current shell functions.

In a local terminal with Ion integration enabled, enter:

```sh
ssh A3
```

When the external configuration does not contain A3 and a vault exists, Ion
treats it as a vault alias. If the vault is locked, Ion first requests unlock and
then continues the original connection. When local authentication is not
enabled, enter the vault password in place. Canceling while waiting, Ctrl+C,
closing the terminal, or a timeout all end the request; Ion does not fall back
to an old plaintext configuration because unlock failed.

A plain `ssh A3` prefers A3 explicitly declared in external OpenSSH (including
configuration from Include and scoped Host wildcard patterns) and does not
request vault unlock. A standalone `Host *` provides default parameters only and
does not shadow vault aliases. When the same name exists externally and in the
vault, use `ssh --ion-vault A3` or select the entry labeled Encrypted vault in
the host manager to connect explicitly to the vault. The host manager keeps the
same-named Config file entry; while the vault is locked, the external entry can
still connect.

Vault aliases themselves are also stored in ciphertext. A simple alias not
declared externally first tries the vault and requests unlock when needed; if
the entry is not found after unlock, it stops and does not guess an external
target again. To use an undeclared external host address directly, run
`/usr/bin/ssh address` to bypass vault routing.

The explicit vault entry point accepts only one alias argument and depends on
Ion shell integration. `command ssh`, an explicit `/usr/bin/ssh`, calls with
complex arguments, remote nested SSH, or disabled shell integration do not have
the same automatic unlock guarantee. Use `type ssh` locally to check whether ssh
is currently wrapped by a shell function.

## 6 Locking and sessions

After the vault is locked, the managed host list is hidden and restored on
unlock; this does not delete hosts. Locking does not actively interrupt existing
SSH/SFTP sessions or transfers in progress.

While creating or editing a connection, opening the editor and typing, clicking,
or scrolling in the editor window refreshes the five-minute idle timer. Activity
in other terminals does not keep the editor window unlocked. Stopping editing
for five minutes, manually locking the vault, or sleeping the Mac still locks
the vault, clears unsaved sensitive edits, and indicates that saved connections
remain in local ciphertext.

The connection editor supports native ⌘C/⌘V/⌘X/⌘A and ⌘Z/⇧⌘Z; ⇧⌘V pastes as plain
text. Key paths can also be selected with Choose… next to Identity file.

The vault locks about five minutes after the last vault operation that
refreshes the timer, and responds to Mac sleep and app quit. Continuous SSH/SFTP
traffic does not extend the vault unlock time indefinitely.

Managed window connections and terminal alias requests use the same unlock
coordinator. Concurrent connections usually need only one authentication in
progress; each request can still be canceled independently.

## 7 Backup and recovery

In Vault, use Export Encrypted Backup… to export an encrypted backup. To
restore, choose Restore Encrypted Backup…, select the file, enter the vault
password for that backup, click Validate Backup first, and confirm replacement
after checking the connection and group counts. An encrypted copy of the current
vault is preserved before replacement.

Changing the vault password does not change the original password of old
backups and does not revoke existing local unlock keys. After restoring another
vault or moving to another Mac, local authentication may need to be enabled
again, and local private key paths also need to be rebound.

While the vault is locked, right-click Unlock Vault in the toolbar and choose
Vault Settings… to reach password recovery and backup entry points. The recovery
key is used for Recover with recovery key, not as an SSH login password.

## 8 Common situations

| Symptom                                                                  | Check and resolution                                                                                                                        |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Host editing has no Authentication                                       | First confirm the vault is created and unlocked, and that you are creating or editing an Ion-managed entry                                  |
| There is no Login password field                                         | First select Password / interactive, then check Save login password in vault                                                                |
| `ssh --ion-vault A3` still only reports the vault is locked              | Confirm Ion is updated and open a new terminal to load the latest shell functions; confirm integration has not been bypassed                |
| No fingerprint prompt appears                                            | Confirm local authentication was enabled successfully; if the system is unavailable, use the vault password                                 |
| Local authentication is unavailable or reports a Keychain error          | Unlock with the vault password first, then turn it off and on again in Vault; signature/access-group issues require developer investigation |
| The remote password or verification code is requested right after unlock | Local unlock and remote SSH authentication are separate steps; check the host save options and server requirements                          |
| Local authentication is off after restoring a backup                     | The current vault has no matching device key; use the vault password first, then enable local authentication again                          |

## 9 Removing this Mac's vault and downloading it again from iCloud

This operation removes only the vault in use on this Mac; it does not delete the
iCloud vault and does not send host deletion records to the cloud. Existing
SSH/SFTP sessions continue under the normal locking rules.

1. Confirm that everything you need to keep has synced successfully with Sync Now. Credentials that exist only on this Mac, private key paths, and unsynced modifications will not all appear in the cloud; keep a local encrypted backup.
2. Unlock the vault, open SSH Host Manager → Vault, and expand **Remove from This Mac**.
3. Click **Back Up and Remove Local Vault…** and choose a safe backup location. The backup must be outside the Ion vault directory and the SSH configuration directory, and it is decrypted with the vault password/recovery key in effect at removal time.
4. After the backup succeeds, a confirmation window appears. Check the backup location and click **Remove from This Mac**. Deselecting the file or canceling confirmation does not remove the local vault; an already exported backup is still retained.
5. When removal finishes, the window shows the **Vault removed from this Mac** completion page with **Restore from iCloud…** and **Restore from Encrypted Backup…**, and **Done** at the bottom closes the window.
6. Click **Restore from iCloud…**, enter the original cloud vault password in the current window, check the counts in Preview Join, then Confirm Merge and Join; on success Ion returns to normal vault settings automatically, with no need to close and reopen or create a new vault first. Canceling the preview returns to the completion page; canceling backup restore also returns to the completion page.
7. **Create a New Vault Instead…** is a secondary entry point; after entering it you can return with **Back to Recovery Options**, and no vault is created merely by opening the form.
8. Check the restored hosts, groups, tags, and favorites; reselect local private keys, enter credentials that exist only on this Mac, and enable local authentication again as needed.

Sync is paused during confirmation; removal cannot start while syncing or
joining. If the backup, vault, or Ion-owned configuration changes before
confirmation, removal stops and you must export and confirm again. If Keychain
cleanup fails, the active encrypted vault is preserved and Ion-owned
configuration that has been moved is rolled back.

Removal cleans up the protected and older local unlock keys for the current
vault and moves the active vault, Ion-owned managed plaintext configuration,
and metadata into a `removed-local-vault-<random>` recovery directory under the
vault directory, so old plaintext hosts do not become active connections again
after removal. External `~/.ssh/config`, external private keys, and other
existing backups are preserved. The recovery directory location is shown in the
window; this is a recoverable local removal, not secure erasure of all historical
copies.

To restore all local information rather than only the fields that cloud sync
allows, use **Restore Encrypted Backup…** to select the backup above, then
confirm restoration after Validate Backup. That restore turns off sync; turn it
back on yourself after checking the result.

## 10 Organizing hosts and groups

The host manager lists each connection's name and target. Search matches the
name, alias, target, group and tags; favorites and external-configuration entries
have their own indicators. Use Clear Filters when a search hides the host you
need. External configuration entries retain their source and are not edited as
vault entries.

Choose **Manage Groups…** from the folder-plus toolbar button or the group
selector's context menu. The group list shows hierarchy and host counts,
including subgroups. **New Group…** creates a top-level group; **New Subgroup…**
creates a child of the selected group. Editing rejects duplicate sibling names
and prevents moving a group under itself or a descendant.

**Choose Hosts…** moves existing hosts into the selected group. A host belongs
to one group, and moving it does not change its SSH endpoint, credentials or
connection settings. A parent-group filter includes its subgroups. Select
multiple hosts for bulk group/tag actions; no individual host details are used
as the selection's settings.

Deleting a group does not delete SSH hosts or credentials. Direct children move
to the parent; deleting a top-level group leaves its direct hosts ungrouped.
Review the destination in the confirmation dialog. If the group changes before
confirmation, check it again rather than continuing with a stale selection.

Group editing requires an unlocked vault. Locking closes pending group edits
and confirmations. Host details expose connection actions and copyable host/user
fields; advanced connection/source information and host deletion remain under
advanced actions. Long labels and paths do not need to be shortened in saved data.
