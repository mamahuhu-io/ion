# Ion Product Module Boundaries

## Goals

Ion inherits Ghostty's terminal core and builds independent identity, data, release, and product capabilities in a product layer. The boundaries exist to reduce long-term sync conflicts, not to rename every upstream type.

The directory ownership of per-platform production projects, shared core, adaptation layers, tests, and release files uniformly follows [Cross-Platform Directory and Module Rules](cross-platform-directory-layout.md). New production code goes where the specification says; prototypes are integrated, and production applications must not depend on probe projects under `test/`.

## Upstream Core Area

The following capabilities follow Ghostty by default; during upstream sync, prefer upstream implementations:

- VT parsing, terminal state machines, and escape sequences.
- Renderer, font shaping, font discovery, and glyph cache.
- PTY, process startup, and the base shell integration protocol.
- Input encoding, clipboard protocol, image protocol, and terminal compatibility.
- The `libghostty` public API and its tests.

Do not modify these modules directly unless required for security, compatibility, or an explicit product requirement. When a modification is necessary, record:

- The reason for the change and the owner.
- Why it cannot be implemented in the Ion product layer.
- The corresponding tests and performance impact.
- Whether it will be reported upstream to Ghostty.

## Ion Product Area

Ion maintains independently:

- Product name, icon, Bundle ID, URL Scheme, and system integration identity.
- Data paths and migration for configuration, cache, logs, crash, state, and themes.
- Signing, notarization, update service, release channels, and download infrastructure.
- Privacy authorization, diagnostics bundles, telemetry policy, and enterprise policy.
- Onboarding, graphical settings, Workspace, task discovery, and session restore.
- AI, approval, audit, remote environments, and team capabilities.

macOS product features preferentially live in independent directories under `macos/Sources/Features/`. Shared product logic belongs in new modules with explicit Ion naming, not scattered across VT, renderer, font, or PTY implementations.

## Adaptation Layer

The product area uses narrow interfaces when calling the core area:

- Extend general capabilities at the existing `libghostty`/Swift boundary.
- Ion-specific policy stays in the product layer; the core layer receives only configuration or actions.
- Platform identity, paths, and network endpoints are injected through build configuration or product services.
- Do not hard-code Ion branding, server addresses, or commercial policy in the core layer.

## Change Review Rules

Ion-specific changes involving the following paths require additional explanation:

- `src/terminal/`
- `src/renderer/`
- `src/font/`
- `src/pty.zig` and PTY platform implementations
- `src/termio/`
- `include/ghostty/`

The review must answer:

1. Can it be done in the product layer?
2. Does it break `libghostty` or configuration compatibility?
3. How will the patch be identified and verified during upstream sync?
4. Are there targeted tests and a performance baseline?

## Naming Rules

- Product identity observable by users, the operating system, and the network uses `Ion`/`ion`.
- Upstream-compatible APIs and internal types may continue to use `Ghostty`/`ghostty`.
- New product modules use Ion business semantics and do not masquerade as upstream core modules.
- Do not rename types or files across the repository solely for visual consistency.
