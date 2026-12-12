# Release Supply Chain

This document specifies the release process. It does not publish a release,
configure GitHub hosting, create tags, or change repository history.

## Source identity

A public release must name a clean, reviewed commit and an annotated Ion tag
such as `v<version>`. Choose the actual version only when preparing a release.
Preserve Ghostty attribution and distinguish Ion tags from upstream tags.
Do not move a published tag or replace an artifact under the same filename.

`zig build dist` archives committed `HEAD`, while a native app build consumes
working files. Commit the intended source before producing either artifact.
The macOS wrapper rejects a dirty worktree in notarization mode, including
untracked files outside ignored local directories. Local verification builds
may record `source_dirty: true` but are not official releases.

The current macOS build number is the first-parent commit count. Do not reset
or rewrite history as part of publication preparation. Any future repository
migration must preserve monotonically increasing build numbers relative to all
previously distributed apps; do not derive a lower number from a shorter history.

## Toolchains and dependencies

- Terminal core: `build.zig.zon` requires Zig 0.17.0 or newer; macOS release
  tooling is validated with 0.17.1. Do not assume all later compilers work.
- Windows renderer and product-policy library retain Zig 0.15.2; the Windows
  terminal core and WebDAV use Zig 0.17.x. See `windows/scripts/build-native.sh`.
- iOS core preparation has its own exact compiler/std-library checks; see
  `dist/ios/README.md` instead of substituting a macOS compiler blindly.
- Swift packages, Windows NuGet dependencies, native SSH dependencies and the
  website use their checked-in lock files/manifests. Verify downloads against
  pinned revisions or hashes, and record compiler/SDK versions used.

The [dependency inventory](dependency-inventory.json) records source-manifest
inputs. It is not an artifact SBOM and does not establish which optional code
was linked. Generate and inspect a platform-specific SBOM and complete license
bundle from each actual distributable. See [open source notices](open-source-notices.md).

## Artifacts and verification

Keep source archives, binary packages, symbols, logs and credentials separate.
Distribute only intended source/binary assets and their public metadata. Private
symbol archives, provisioning material, build caches and raw build logs do not
belong in a GitHub release upload by default.

For each artifact record version, build number, channel, full source commit,
tag, target architectures, minimum OS, toolchains, size and SHA-256. Preserve
macOS signature, Hardened Runtime, secure timestamp and notarization tickets.
Record candidate acceptance separately from unit/model test results.

The macOS wrapper produces `manifest.json` and `SHA256SUMS`. Review them and
verify the final downloaded bytes independently before announcing availability.
A checksum detects changed bytes; publisher identity additionally depends on
trusted signing and the authenticated publishing channel.

## Hosting, updates and public metadata

Use [release status](release-status.md) to distinguish source milestones from
verified distribution records. Choose the canonical repository and download
locations before publication.
Upload candidate assets to a draft, inspect them, then publish only after the
[release checklist](release-checklist.md) passes. The optional [GitHub release workflow](github-release-updates.md) defaults to build-only and requires explicit publication input. Never reuse Ghostty signing keys or update feeds.

Website download arrays stay empty and indexing protection stays enabled until
real URLs and policy/deployment behavior have been reviewed. Add actual release
pages and the version/commit/compare routes expected by `UpdateViewModel.swift`.
Automatic updates remain disabled until the Ion appcast, matching update key,
HTTPS artifacts, checksums and upgrade paths have been tested together.

## Repository history

Deleting files in the current tree or adding ignore rules does not remove old
commits. Before making a repository public, review every branch/tag intended
for publication, commit metadata, internal documents, screenshots and test data.
This preparation does not authorize rewriting history or pushing any refs. If a
real credential is discovered, revoke/rotate it and determine a cleanup process
before publication. Keep the original private repository until that decision.
