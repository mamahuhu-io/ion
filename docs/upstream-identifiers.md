# Ghostty Upstream Identifier Inventory

## Inventory Scope

Run the following from the repository root:

```sh
rg -l 'Ghostty|ghostty|com\.mitchellh|ghostty\.org|github\.com/ghostty-org' \
  --glob '!docs/**'
```

Re-run the inventory after every upstream synchronization. File counts change with each synchronization and are intentionally omitted; the inventory groups files by top-level directory:

| Scope                       | Files | Handling decision                                                                                      |
| --------------------------- | ----: | ------------------------------------------------------------------------------------------------------ |
| `src/`                      |     — | Core internal names retained by default; runtime identifiers and user-visible content must be isolated |
| `macos/`                    |     — | Swift/C API internal types may be retained; product identity and user-visible content must be replaced |
| `po/`                       |     — | Upstream translation sources may be retained; review user-visible branding before release              |
| `example/`                  |     — | libghostty API examples retained                                                                       |
| `pkg/`                      |     — | Upstream packaging logic retained; Ion releases use separate package names and metadata                |
| `include/`                  |     — | `libghostty` public API compatibility names retained                                                   |
| `test/`                     |     — | Test names corresponding to upstream APIs retained                                                     |
| `dist/`                     |     — | Upstream templates may be retained; Ion's actual release entry points must be replaced                 |
| `nix/`, `flatpak/`, `snap/` |     — | Disabled when not shipped in the first release; complete identity isolation before enabling            |
| Root and other              |     — | License, contribution notes, and internal build names retained; review product entry points separately |

## Classification Rules

### Must Retain

- Ghostty's original copyright and MIT License in `LICENSE`.
- Symbols in `include/ghostty*` and the Zig/Swift FFI that are required for upstream API compatibility.
- Internal types, tests, and comments in core implementations such as VT, renderer, font, and PTY.
- Real source links to upstream source code, licenses, security advisories, or contribution history.

### User-Visible Content to Replace

- App name, menus, About, error messages, settings descriptions, and help entry points.
- App icon, installer name, CLI main command, and product names in documentation.
- Update prompts, release notes, download URLs, and support URLs.

Do not perform indiscriminate global replacement.

### Runtime Identifiers to Isolate

- `com.mitchellh.ghostty` Bundle ID, application ID, D-Bus name, and log subsystem.
- `~/.config/ghostty`, Application Support, cache, state, crash, and theme paths.
- Ghostty appcast, update public key, crash upload endpoint, and telemetry endpoints.
- URL scheme, UTI, Services, App Intents, and Dock Plugin identifiers.

These items are release blockers until isolated.

### Build-Internal Names to Retain

- `Ghostty` Swift/C/Zig type names and the `libghostty` library name.
- `Ghostty.xcodeproj`, upstream test names, and internal build script names.
- Names in upstream packages, examples, and compatibility documentation.

Retaining these names reduces upstream synchronization conflicts. Isolate them only when they enter the user interface, system registration information, or data paths.

## Retained Identifiers

The following identifiers remain retained for interface compatibility, resource lookup, or provenance:

- `libghostty`, `GhosttyKit`, `ghostty_*`, `xterm-ghostty`, and `window-theme=ghostty`.
- Internal CSS, file-type, and resource directories; Xcode project and module names.
- `GhosttyCommit` and `GhosttyBuild` build metadata.
- The Wayland quick-terminal namespace and the XTVERSION terminal identification response.
- Upstream dependencies, real source links, licenses, and contributor attribution.
- `GHOSTTY_MAC_LAUNCH_SOURCE`, `GHOSTTY_QUICK_TERMINAL`, and test-only UserDefaults variables.
- Vim/Neovim `makeprg` calls `ion +validate-config`; internal compiler, filetype, and syntax names retain `ghostty`.
- Sublime/bat Ion Config adds the `.ion` extension; the original `.ghostty` association and `source.ghostty` scope are retained.
- Legacy `.ghostty` extensions, internal syntax scopes, and API and terminal protocol identifiers.

These retained items support interface compatibility, resource lookup, or provenance; they are not Ion's external brand.

## Product Naming Rules

User-visible product names and open-source contribution entry points use Ion; the goal is not zero Ghostty matches repository-wide.

- CLI main help, action help, error messages, theme preview, and startup diagnostics use Ion.
- Configuration and keybinding documentation sources and generated web pages use Ion; upstream version history still labels the original Ghostty versions.
- Man page display and installed filenames are `ion(1)`/`ion(5)`; the internal mdgen entry remains `ghostty`.
- The source distribution package and archive top-level directory use `ion-<version>`.
- Nix package names, flake outputs, overlays, VM users, and test commands use Ion; inherited Ghostty Cachix trust configuration is removed, while dependency sources and compatibility resource paths are retained.
- GTK translations use Ion for product text; translator and original-author copyright headers are retained.
- The gettext template is `po/io.mamahuhu.ion.pot`, matching the existing generator domain.
- CONTRIBUTING, HACKING, AI_POLICY, and discussion templates use Ion's own contribution process.
- No public GitHub repository URL is configured; feedback uses the current Ion repository entry and existing documentation domain. Do not invent public repository links or direct users to the upstream tracker.
- Workflows that depend on upstream-specific infrastructure have been removed from the public tree. Ion repository checks use standard runners; this does not imply native build or release verification has passed.
- iOS `PRODUCT_NAME` and product references use `Ion`/`Ion.app`; the display name is `Ion`, and the bundle ID is `io.mamahuhu.ion.ios`. The internal target remains `Ghostty-iOS`, with the Swift module fixed as `Ghostty_iOS`.

`.github/scripts/check-product-identity.py` checks public entry points, translation branding, and copyright baselines; it does not replace per-platform UI, configuration isolation, network endpoint, or full release-package verification.
