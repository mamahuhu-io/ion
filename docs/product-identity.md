# Ion Product Identity

## Confirmed Identifiers

| Item | Official value |
|---|---|
| Product name | `Ion` |
| Legal entity | `Mamahuhu` |
| macOS Release Bundle ID | `io.mamahuhu.ion` |
| macOS Debug Bundle ID | `io.mamahuhu.ion.debug` |
| Dock Tile Plugin Bundle ID | `io.mamahuhu.ion.dock-tile` |
| Unit test Bundle ID | `io.mamahuhu.ion.tests` |
| UI test Bundle ID | `io.mamahuhu.ion.uitests` |
| Apple Team ID | Configured by the distributor (environment variable `ION_APPLE_TEAM_ID`) |
| URL Scheme | `ion` |
| macOS CLI and app executable name | `ion` |
| iOS artifact and executable | `Ion.app` / `Ion` |
| iOS Bundle ID | `io.mamahuhu.ion.ios` |
| Website | `https://ion.mamahuhu.io` |
| Help center | `https://ion.mamahuhu.io/docs` |
| Support email | `support@mamahuhu.io` |
| Copyright | `Copyright © 2026 Mamahuhu. All rights reserved.` |

Before official signing, notarization, or public release, reconfirm that the legal entity and domain are controlled by the distributor.

## Naming Boundaries

- Product identity observable by users, the operating system, and external tools uses `Ion` or `ion`.
- `GhosttyKit`, `libghostty`, the C/Zig APIs, and internal Swift types retain their upstream names.
- Ghostty's original copyright, MIT License, upstream source links, and contribution history must be retained.
- macOS Debug and Release use different Bundle IDs and can be installed side by side.
- Ion and official Ghostty use different Bundle IDs, UTIs, notification names, and UserDefaults suites.

## Platform Scope

macOS product identity is defined above. Linux/GTK uses the Ion identity and install entry points; see [Linux Product Identity](./linux-product-identity.md). The iOS artifact is also `Ion.app`, with display name and executable `Ion` and Bundle ID `io.mamahuhu.ion.ios`. The internal target remains `Ghostty-iOS` and the Swift module explicitly remains `Ghostty_iOS`.
