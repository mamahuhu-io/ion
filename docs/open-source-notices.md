# Ion Open Source Notices

## Ion and Ghostty

Ion is developed on top of the Ghostty open source project and preserves
Ghostty's original copyright notice and MIT License. Ion's productization
changes include an independent product identity, graphical configuration,
release infrastructure, diagnostics, privacy boundaries, and later
Ion-specific features.

The top-level [LICENSE](../LICENSE) is the primary license text that must
accompany source and binary distributions:

```text
MIT License
Copyright (c) 2024 Mitchell Hashimoto, Ghostty contributors
Copyright (c) 2026 Mamahuhu and Ion contributors
```

Ion release packages, DMGs, zips, source archives, and the About window's
license entry must not remove or hide the original Ghostty copyright notice.

## Third-Party Licenses

The MIT license for Ion does not replace the licenses of dependencies or assets.
The source inventory is generated from checked-in manifests:

```sh
python3 dist/source_inventory.py
python3 dist/source_inventory.py --check
```

[dependency-inventory.json](dependency-inventory.json) records Zig source inputs,
Swift pins, Windows native SSH packages and NuGet resolutions, WebDAV XML,
optional highlighting, website lockfile hashes and license provenance. It
includes optional/build-only components and is **not an artifact SBOM**.

| Component / scope                         | Authoritative source and retained notices                                                                                                                                                                     |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ghostty upstream core and Ion changes     | [LICENSE](../LICENSE); preserve both copyrights                                                                                                                                                               |
| Embedded fonts                            | [Font inventory](../src/font/res/README.md), [OFL](../src/font/res/OFL.txt), [MIT](../src/font/res/MIT.txt), [BSD 2-Clause](../src/font/res/BSD-2-Clause.txt)                                                 |
| Nerd Fonts symbols and tools              | [Vendor license](../vendor/nerd-fonts/LICENSE); source pin in `build.zig.zon`                                                                                                                                 |
| macOS Sparkle                             | Exact revision in `Package.resolved`; [complete license including bundled-component notices](../licenses/sparkle/LICENSE)                                                                                     |
| iOS SSH and transitive Swift dependencies | `Package.resolved`; [offline SSH license bundle](../macos/Sources/App/iOS/MobileSSH-Licenses.txt), including Citadel, BigInt and Swift packages                                                               |
| Windows native SSH                        | [Dependency manifest](../windows/third-party/ssh-dependencies.json), [libssh2](../windows/third-party/libssh2-COPYING.txt), [OpenSSL](../windows/third-party/OpenSSL-LICENSE.txt) and pinned patch provenance |
| Shared WebDAV XML                         | `ion-core/scripts/build-webdav.py`; [libxml2 copyright/license](../licenses/libxml2/Copyright)                                                                                                                |
| Windows theme collection                  | [Theme license](../windows/Ion.Platform/Resources/THEMES-LICENSE.txt); individual theme copyrights remain with their authors                                                                                  |
| Optional SwiftHighlight extension         | [Wrapper MIT](../extensions/text-highlighter/LICENSE), [SwiftHighlight MIT](../extensions/text-highlighter/licenses/SwiftHighlight.LICENSE), `upstream.lock.json`; separately distributed                     |
| Core native/build dependencies            | `build.zig.zon`, `pkg/*/build.zig.zon`; [retained pinned-source license snapshots](../licenses/README.md)                                                                                                     |
| stb image components                      | License alternatives and full text in `src/stb/stb_image.h` and `src/stb/stb_image_resize.h`                                                                                                                  |
| AFL++ helper                              | [MIT](../pkg/afl++/LICENSE); development/fuzzing scope                                                                                                                                                        |
| Website                                   | `website/package.json` and `website/pnpm-lock.yaml`; separate deployment dependency scope                                                                                                                     |

The [snapshot provenance](../licenses/provenance.json) records exact source hashes
and original paths. Preserve LICENSE/NOTICE files in downloaded dependencies.
Changing a dependency pin requires reviewing its license, nested notices and the
snapshot provenance. Hash checks establish agreement with the recorded snapshot;
they are not a legal or vulnerability audit.

For binary redistribution, inspect which components were actually linked. Pay
particular attention to FreeType's alternative licenses, libintl's LGPL terms,
font notices, and static libraries. Where a dependency requires corresponding
source, relinking material or additional notices, include them with the artifact
or use an appropriate build configuration. Do not infer that every dependency
inherits Ion's MIT license.

When adding dependencies, fonts, icons, binary tools, or vendored code, update
this document at the same time and confirm that the license permits Ion's
distribution model.

## Release Package Requirements

Every distributable artifact must:

- Include or link from inside the app to the Ion/Ghostty primary license.
- Preserve the original Ghostty copyright notice.
- Preserve third-party license text or an equivalent accessible entry point.
- Not use the Ghostty name in misleading branding; use it only for upstream
  provenance, licensing, attribution, and compatibility APIs.
- Generate a platform-specific SBOM, verify the complete license/NOTICE bundle, and record the Git commit, version, build number, channel, and checksums for the
  artifact in the release notes.

## About and Documentation Entry Points

The open source entry point in the About window, help content, or settings
should link to at least:

- `LICENSE`
- `docs/open-source-notices.md`
- `docs/upstream-sync.md`
- `docs/upstream-identifiers.md`

Every release must expose these entry points either inside the app or in its
bundled documentation.
