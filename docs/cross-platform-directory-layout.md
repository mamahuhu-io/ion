# Ion Cross-Platform Directory and Module Rules

This document is the unified basis for assigning ownership of new platform code, integrating prototypes, and migrating directories. It is used together with [Product Module Boundaries](product-boundaries.md). Feature scope and release acceptance are defined in [Platform Support](platform-support.md) and the platform development guides.

This specification governs new modules. Apple and GTK projects keep their existing directories.

## 1. Current Directories and Target Layout

This section defines module responsibilities and dependency direction while preserving existing project paths. A directory's presence does not mean the corresponding platform functionality is implemented.

| Directory        | Current status                                                                                                  | Responsibility                                                                                                         |
| ---------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `macos/`         | Existing                                                                                                        | Apple projects, Swift UI, platform services, and tests for macOS and iPhone                                            |
| `src/apprt/gtk/` | Existing                                                                                                        | Linux/FreeBSD GTK client runtime; not moved to a new root `linux/` directory                                           |
| `windows/`       | Host, vault, and SFTP implemented; shared WebDAV core integrated                                                | Production Windows C#/WinUI client and platform bindings                                                               |
| `android/`       | Preview SSH/vault client; shared product rules and WebDAV integrated                                            | Production Kotlin/Compose client and JNI integration                                                                   |
| `src/`           | Existing                                                                                                        | Shared Zig terminal core and its platform adaptations; does not contain host management, sync, or other product policy |
| `src/windows/`   | Implemented                                                                                                     | Windows terminal objects, ConPTY sessions, input, and frame ABI; the WinUI runtime lives in `windows/`                 |
| `ion-core/`      | Graph validation, sync revision and merge rules, and the shared Apple, Windows and Android WebDAV protocol core | Cross-platform pure product rules extracted as actual needs arise                                                      |
| `include/`       | Existing                                                                                                        | Public or platform-host ABI headers for the terminal core                                                              |
| `test/`          | Existing                                                                                                        | Independent probes; cross-process, cross-language, protocol, and device integration tests                              |
| `dist/`          | Existing, extended per platform                                                                                 | Packaging, signing, installation, and release assets/scripts; no production runtime implementation                     |
| `docs/`          | Existing                                                                                                        | Current guides, public contracts, policies, and repeatable procedures                                                  |

The following tree summarizes existing production modules and their responsibilities.
Create additional directories only when their first real production module lands:

```text
Ion/
├── macos/                         Keeps its current name and hosts both macOS and iOS
│   ├── Ghostty.xcodeproj/         Apple targets and build configuration
│   ├── Sources/
│   │   ├── App/iOS/               iPhone-specific entry point and adaptations
│   │   ├── Ghostty/               Existing Apple terminal host
│   │   └── Features/              Apple product features, isolated per feature
│   ├── Tests/
│   └── GhosttyUITests/
├── windows/                       Native Windows client and managed host bindings
│   ├── Ion.App/                   WinUI entry point, windows, pages, view models
│   ├── Ion.Platform/              Windows system services and concrete implementations
│   ├── Ion.SSHHelper/             PowerShell SSH bridge console process
│   ├── Ion.NativeBridge/          Managed ABI bindings, handles, and native surface bridging
│   ├── Ion.Tests/                 Application and platform-binding tests
│   └── Ion.Updater/               Detached signed-package update installer
├── android/                       Native Android candidate client
│   ├── app/                       Compose UI, navigation, application assembly
│   ├── terminal/                  Surfaces, InputConnection, JNI lifecycle
│   ├── platform/                  Keystore, SAF, background services, and other adaptations
│   └── data/                      Local persistence and shared-rule adaptation
├── src/
│   ├── terminal/                  VT, terminal state, and escape sequences
│   ├── renderer/                  Native terminal drawing and graphics backends
│   ├── font/                      Font technology core
│   ├── windows/                   Windows Zig terminal adaptation
│   └── apprt/gtk/                 Existing Linux/FreeBSD client
├── ion-core/                      Added incrementally as reuse needs arise
│   ├── src/                       Pure product models, projections, merge, and state machines
│   ├── include/                   Versioned C ABI for the product-rule modules
│   ├── tests/                     Cross-platform consistency vectors
│   └── *.zig                      Standalone test roots
├── include/
│   ├── ghostty/                   Existing core ABI
│   └── ion/                       Ion terminal host ABI, e.g. windows_core.h
├── test/
│   ├── windows/                   Probes and independent Windows tests
│   └── android/                   Loopback SSH/TLS DAV instrumentation fixtures
├── dist/                          Keeps each platform's existing release directory
└── docs/
```

This tree only shows responsibilities; it does not require splitting every logical module into a separate project or dynamic library immediately. Android unit and instrumentation tests sit with their Gradle module under `src/test/` and `src/androidTest/`; no redundant root-level `android/tests/` directory is created.

## 2. Ownership Rules for Production Code

### Terminal Core and Product Rules

VT, terminal state, rendering, fonts, PTY, and input protocols belong to the `src/` technical core. Windows terminal objects, ConPTY integration, and ABI ownership wrappers may be organized under `src/windows/`; shared process/PTY code remains in the existing shared modules and is not duplicated for each client. Android Zig platform adaptations add their modules when a real need arises.

Host/group validation, sync projection, conflict merge, and transport queue pure rules belong to `ion-core/`. Platform cryptography, credential storage, network transport, and file authorization belong to each client's adaptation layer. Windows and Android call shared product-rule ABIs; Apple keeps Swift rule implementations checked against common vectors. All four app platforms use the shared WebDAV runtime, with native transport adapters. Existing clients are not rewritten just to unify directory layout.

`include/ion/windows_core.h` describes the terminal host boundary; `ion-core/include/` describes the product-rule boundary. They are different interfaces: do not copy the same header or maintain an identically named contract in two directories; each build rule produces its own installed output.

### Applications and Platform Adaptation per Platform

- Apple: continue using `macos/`; product features preferentially live under `Sources/Features/`, iOS-specific entry points and platform differences stay in the existing iOS area, and shared Swift code follows the existing project organization.
- Windows: UI goes in `Ion.App`; Windows credentials, files, and other system services go in `Ion.Platform`; DLL loading, SafeHandle, callback keep-alive, architecture checks, and surface interop go in `Ion.NativeBridge`. Platform services are called through interfaces; the bridge does not reference the UI project.
- Android: Compose pages go in `app`; terminal surfaces and JNI go in `terminal`; system services go in `platform`; data storage and rule adaptation go in `data`. JNI does not hold an Activity long term, and the Zig core does not reference Compose types.
- Linux/FreeBSD: keep the GTK project path; additional product features are added along product-layer boundaries, and directory planning alone does not mean SSH/SFTP/sync are supported.

The client application assembles dependencies in the direction "application → platform services/host bindings → narrow core interfaces". The terminal core and pure product rules do not depend in reverse on WinUI, SwiftUI, Compose, or concrete credential services.

## 3. Prototype Integration and Cleanup

Production application builds must not reference source code, projects, DLL paths, or caches from test probes or local-only archives. Tests may call production modules; production modules must not depend in reverse on test projects.

Reusable logic from prototypes moves into the production modules. Minimal probes may remain as independent tests, but production modules never depend on them. Keep D3D11 mapping notes only as reference; the production renderer or bridge module is the sole implementation, and a fixed-text demo is not renamed and shipped as-is. Independent test scripts stay in `test/`; production build entry points belong to the application project or shared build modules; packaging entry points go in `dist/`. `artifacts/`, `bin/`, and `obj/` remain ignored.

When integrating a prototype, identify its owner, implement it in the production module, update build references, re-run the relevant prototype and integration checks, confirm the production build has no test-path dependency, then remove the superseded duplicate implementation from the public tree. Preserve historical probes in a local-only archive when needed. Retained public probes keep only minimal verification logic that calls production code; do not maintain a second product core long term.

Do not delete unique evidence, user data, shared toolchains, or shared NuGet/Zig caches. Logs, screenshots, and binaries stay local by default; never add runtime output or credentials to Git. Keep build commands, versions, results, and evidence locations in the relevant platform documentation.

## 4. Migration Rules

Every actual migration must confirm that build entry points, resource paths, project references, tests, and release scripts are all updated, and must retain the corresponding platform runtime evidence. When the Apple/GTK paths are unchanged, no separate application build is needed for this document; renaming them to `apple/` or migrating GTK should be a separate task, checked against Xcode, Zig, packaging, signing, and CI before implementation.
