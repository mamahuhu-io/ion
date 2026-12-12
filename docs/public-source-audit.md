# Public source audit

Run these checks locally before choosing the source and refs to publish. No
command here pushes refs, changes visibility, rewrites history or rotates keys.
Keep audit reports private, even when secret values are redacted: paths, commit
metadata and filenames can reveal internal context.

## Current tree

```sh
python3 test/public-source-checks.py
python3 dist/source_inventory.py --check
python3 .github/scripts/check-product-identity.py
```

The public-source check covers entry points, local links, English Markdown and
selected comment lines, common credential patterns and private context. It does
not inspect every secret format, binary, image or historical object. Review
screenshots, test data, vendored assets and actual artifact contents manually.
The license inventory is a source snapshot, not an artifact SBOM or legal audit.

## History secret scan

The repository checks install the pinned [Gitleaks CLI](https://github.com/gitleaks/gitleaks) from its Go module and
scan available refs with redacted output. For a local audit, install the same
version in an ignored tool directory (Go 1.23 or later is required):

```sh
mkdir -p .build/public-source-audit/bin
GOBIN="$PWD/.build/public-source-audit/bin" go install github.com/zricethezav/gitleaks/v8@v8.24.2
.build/public-source-audit/bin/gitleaks git --no-banner --redact=100 --log-opts=--all --report-format=json --report-path=.build/public-source-audit/history-redacted.json
```

This scans locally available history; a shallow checkout or unfetched ref is
incomplete. Before publication, inventory the intended branch/tag refs and make
sure their complete history is available. Review commit author metadata, removed
internal documents and private infrastructure separately from secret matches.
A successful secret scan does not establish that the history is suitable to publish.

Investigate findings without printing values in chat or public CI logs. A match
in a synthetic fixture still needs review; do not suppress a whole test directory
or baseline every old finding. `.gitleaks.toml` retains the default detection rules
and permits only reviewed noncredential source lines or complete parser/test blocks
at exact paths. `test/secret-scan-fixtures.py` verifies that new credential values
in those paths remain detectable. A private development checkout may additionally
retain exact historical fingerprints in `.gitleaksignore`; do not carry private
history metadata into a fresh public source snapshot. If an exception is justified, document the exact
fixture/fingerprint and why it cannot authenticate to a real service. Revoke a
real exposed credential before deciding how to remove it from publishable history.

## Source exports

Create official archives from a reviewed, committed source, using `zig build dist`
or `git archive` for the selected ref. Include the root `docs/` directory with
its public guides, privacy statements, license inventory and release procedures.
The README and contributor/build guides depend on these files. An export that
omits them is not a complete public source distribution.

For a complete archive, run `git archive --format=tar HEAD` and write its output
outside the extracted source tree. Extract into a new directory and run the
snapshot check below before publishing or building it. A raw working-directory ZIP may include
ignored private archives, signing data and build caches. Committed exports still
need content review because ignore rules do not untrack existing files.

In a clean, extracted archive, before building, run:

```sh
python3 test/public-source-checks.py --snapshot
```

Use the snapshot check without `--without-docs` for an official source archive.
That compatibility option is for intentionally incomplete test exports and skips
documentation requirements; it cannot establish that public documentation is complete.

The checker rejects private archives, generated directories and unreviewed
symlinks in an export. Do not copy the developer candidate bundle or raw audit
reports into release assets. Only publish the reviewed source/artifact set after
the [release checklist](release-checklist.md) passes and publication is authorized.
