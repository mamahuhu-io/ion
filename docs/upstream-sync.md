# Ghostty Upstream Synchronization Guide

## Current Baseline

- Upstream repository: `https://github.com/ghostty-org/ghostty.git`
- Baseline tag: `v1.4.0`

The baseline tag is the common ancestor for three-way merges.

## Remote Configuration

Each clone must configure the remote separately; Git does not commit remote configuration to the repository.

```sh
git remote add upstream https://github.com/ghostty-org/ghostty.git
git remote set-url --push upstream DISABLED
git fetch upstream --tags --prune
```

Check the configuration:

```sh
git remote -v
git rev-parse v1.4.0^{commit}
```

`upstream` is used only to read Ghostty's official code. Ion code is pushed only to `origin`.

## Verify the existing baseline

The maintained Ion history already includes the Ghostty `v1.4.0` baseline.
Check ancestry in a complete clone before starting synchronization:

```sh
git rev-parse --is-shallow-repository
git rev-parse v1.4.0^{commit}
git merge-base --is-ancestor v1.4.0 HEAD
```

The ancestry check must exit successfully. A missing tag, shallow history or a
source archive without `.git` cannot establish the baseline; obtain the required
history before merging. Do not repeat an initial `ours` merge or combine
unrelated histories to make a failed check pass. Reconstructing provenance for a
new snapshot import is a separate maintainer-reviewed migration.

## Regular Synchronization Workflow

1. Create a `chore/sync-ghostty-<version>` branch from the latest `master`.
2. Run `git fetch upstream --tags --prune`.
3. Prefer Ghostty stable tags; for security fixes, you may choose a specific reviewed commit.
4. Run `git merge --no-ff <tag-or-commit>` to preserve the synchronization merge node.
5. Resolve conflicts according to the principles below and record decisions in the commit message.
6. Run builds, targeted tests, terminal compatibility smoke tests, and macOS UI smoke tests.
7. Compare performance, package identifiers, data directories, update endpoints, and network requests.

Use merge for every upstream synchronization; do not rebase shared Ion history. This preserves upstream synchronization merge nodes and keeps later conflicts traceable.

For the minimum quality gates after synchronization, see [Ion Upstream Synchronization and Quality Gates](./upstream-quality-gates.md).

## Conflict Resolution Principles

Priority from highest to lowest:

1. Preserve security fixes, terminal protocol compatibility fixes, and dependency vulnerability fixes.
2. Preserve Ion's Bundle ID, data directories, update service, signing, and privacy boundaries.
3. Preserve Ion's user-visible branding and product features.
4. Prefer upstream implementations for core modules such as VT, renderer, font, and PTY.
5. Do not silently choose one side for a conflict that cannot be decided immediately; record the file, both sides' intent, and the owner.

Record at least the following for each synchronization:

- Upstream start and end commits and tags.
- The merge commit.
- Conflicting files and resolution decisions.
- Skipped upstream commits and the reason.
- Build, test, performance, and release verification results.

## Rollback

If the synchronization branch is not merged, discard it. If it has been merged, use `git revert -m 1 <merge-commit>`; do not rewrite shared branch history.
