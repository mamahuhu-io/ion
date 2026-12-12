# Ion Privacy Policy for iPhone and iPad

2026-11-30

## Operator and Contact

Ion for iPhone and iPad is provided by Mamahuhu. For privacy questions, contact support@mamahuhu.io. This policy covers the mobile app; the macOS app has additional local terminal and file features.

## Local Data and Credentials

Ion stores host settings, groups, tags, favorites, recent connection records and interface preferences on this device. Imported private keys and local server trust records are stored in this device's Keychain. A configured vault stores its contents encrypted. Passwords and key passphrases are saved only when you choose to save them.

## Your SSH Servers

When you connect, Ion sends authentication data and terminal input over SSH to the server you select and displays its responses. Commands run on that server. Its operator controls server-side logging and retention. Ion does not send your private key material to the SSH server; public-key authentication uses signatures.

## Optional iCloud Sync

iCloud sync is off until you enable it. It stores encrypted SSH vault data in the private CloudKit database of your Apple Account and exchanges it with devices you connect to the same vault. Host details and organization are synchronized. Login passwords and key passphrases are included only for connections where you explicitly enable credential sharing. Private key contents, local key paths, server trust records, terminal appearance and recent connection records are not included in the sync payload.

## Optional WebDAV Sync

If you choose WebDAV, Ion sends encrypted SSH vault data to the HTTPS server you
configure. The WebDAV service password is stored in this device's Keychain and
is not included in the vault. Private key contents, local key paths and server
trust records are excluded. Login passwords and key passphrases are included
only for connections with explicit credential sharing. The service operator
controls server logs, backups and retention. Turning off sync leaves the remote
vault in place; manage stored copies through your service provider.

## Diagnostics and Tracking

Ion does not include advertising or usage analytics and does not automatically upload terminal contents, clipboard contents, credentials or diagnostic logs to Mamahuhu. Apple may process platform diagnostics according to your device settings. Information you voluntarily send to support is used to handle your request; do not send passwords or private keys.

## Permissions and Files

Local network access is used to reach servers you choose. File access is limited to app data and files you select for import. Face ID or device authentication can protect access to local secrets; Ion does not receive biometric templates or your device passcode. Copy and paste use the system clipboard when requested.

## Your Choices and Data Removal

You can edit or delete hosts and server trust records in Ion and turn off iCloud or WebDAV sync in its settings. Deleting a synchronized host can propagate to linked devices. Turning off sync does not delete the cloud vault. Removing the app does not guarantee deletion of Keychain items, iCloud data, device backups or server logs. Manage iCloud data and device backups through Apple's settings and contact support for guidance if needed.

## External Services and Policy Changes

SSH servers, Apple iCloud, your selected WebDAV provider and your mail or browser apps process data under their own terms. Opening the policy website or contacting support is your choice. Material changes to Ion's data handling will be reflected in an updated policy. Mamahuhu does not sell terminal content or credentials.

[support@mamahuhu.io](mailto:support@mamahuhu.io) · [Privacy policy](https://ion.mamahuhu.io/privacy)
