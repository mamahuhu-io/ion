# Documentation and language policy

English is the authoritative language for Ion source documentation, explanatory
comments, API descriptions, test names, build instructions, release notes and
maintainer-facing diagnostics. Write for contributors who have no knowledge of
private development sessions or a maintainer's local environment.

## Public content

Keep current user guides, architecture/contracts, security/privacy statements
and repeatable build, test and release procedures in the public tree. State the
applicable platforms at the start of platform-specific guides. Separate source
support, build capability and completed release acceptance. The
[platform matrix](platform-support.md) defines the advertised scope.

Describe final behavior and stable constraints. A public ADR may preserve a
useful design decision and its rationale, but should be written as a standalone
English document. Test counts, local branches, device installation records and
session-specific statements belong with private candidate evidence.

Store local progress reports, environment inventories, raw logs, signing
configuration, screenshots pending privacy review and superseded implementation
notes in an ignored private archive. Never link a public build or document to
that archive. Moving a file does not remove its earlier Git history.

## Language exceptions

- Keep translated UI resources, native language names and website translations.
  Website translations must have a corresponding English page and stay aligned
  with its behavior, limits and privacy statements.
- Preserve multilingual input, Unicode/IME/width examples and test fixtures.
- Preserve original upstream licenses, copyright notices and quoted identifiers.
- Do not translate terminal output, filenames or other user-provided content.

Use the localization system for UI messages. Prefer stable semantic resource keys
for new messages where the platform supports them. Existing Chinese source keys
and bilingual compatibility helpers remain valid until deliberately migrated
with resource and fallback verification. Do not bulk-replace them with English:
that can break lookups or change saved behavior.

New internal errors should use stable error codes and English diagnostic text;
map them to localized user messages at the UI boundary. Avoid returning raw
exception text to users. Migrate existing errors in focused platform changes,
with tests of their callers, rather than during documentation maintenance.

## Review and enforcement

Run `python3 test/public-source-checks.py`. It rejects Han text in first-party
Markdown prose, allowing inline/fenced code and explicitly named Chinese website
translations. It also checks standalone comment lines in the native application, Android
app/platform/data and shared `ion-core` directories. This is a guard for common mistakes, not a language parser: reviewers
must check mixed-language prose, inline/block comments, strings and translations.
Original third-party notices and Unicode fixtures must remain intact.

When changing behavior, update the relevant guide and translations together.
Record the candidate commit and actual acceptance separately. See
[public source auditing](public-source-audit.md) and the
[release checklist](release-checklist.md).
