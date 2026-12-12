# SSH Connection Source Isolation

Applies to: macOS SSH Host Manager and Ion shell integration. See [platform support](platform-support.md).

## Behavior

- `ssh alias` matches explicitly declared external hosts first (including configuration from Include and scoped Host wildcard patterns); a match does not trigger vault authentication. When names collide, the external entry wins.
- If the external configuration does not declare the alias and a vault exists, plain `ssh alias` restores the vault connection behavior. When the vault is locked, Ion requests unlock; after unlock, if the entry is missing, it stops and does not fall back to a guessed external target. `Host *` provides default parameters only and does not determine alias ownership.
- Vault aliases are stored only in ciphertext; to resolve simple aliases not declared externally, the vault must be unlocked first. To connect directly to an undeclared external address, use `/usr/bin/ssh address`.
- `ssh --ion-vault alias` is the explicit vault entry point in Ion shell integration and accepts only one safe alias. When the vault is locked, it unlocks first; if there is no vault or no such entry, it fails.
- Explicit vault connections stop on cancellation, timeout, or preparation failure and do not fall back to an external entry with the same name.
- The host manager keeps and labels Config file and Encrypted vault entries separately; selection, the resolution cache, and session configuration are distinguished by source.
- External connections keep OpenSSH's own password, key passphrase, and server fingerprint verification. Ion does not modify the user's SSH configuration, private keys, or vault data.
