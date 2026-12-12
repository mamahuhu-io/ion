# Public Source and Release Checklist

Unchecked items are gates for a future release, not claims of completed acceptance.
Keep a copy of this checklist with each candidate's exact commit and artifacts.

## Before making source public

- [ ] Review the complete proposed diff, including intended file removals.
- [ ] Select the canonical repository URL and confirm repository ownership.
- [ ] Review intended branch/tag history, commit metadata and removed internal
      records for credentials, personal information and infrastructure details.
- [ ] Run the [public source audit](public-source-audit.md), including history
      secret scanning, and manually review fixtures and screenshot contents;
      revoke any real exposed credentials before publication.
- [ ] Review English docs/comments, translation alignment and platform scope;
      exclude private progress reports and candidate evidence.
- [ ] Include the root `docs/` directory in the proposed source export and run
      `python3 test/public-source-checks.py --snapshot` on the extracted archive
      without `--without-docs`.
- [ ] Confirm README links, installation instructions, platform status, build
      instructions, contributor policies, support mailbox and private
      vulnerability-reporting channel.
- [ ] Verify source attribution and third-party notices, including vendored assets.
- [ ] Run repository checks and the portable Windows language migration checks.
- [ ] Validate source builds on clean environments for the advertised platforms.
- [ ] Configure repository protections, least-privilege Actions permissions and
      available secret-scanning/push-protection features before accepting contributions.

No GitHub push, repository-visibility change or history rewrite is part of local
source preparation. Do not publish the private repository's refs wholesale.

## Before producing public binary artifacts

- [ ] Select version/channel and a reviewed, committed source; verify a clean
      worktree and ensure build numbers do not decrease from installed versions.
- [ ] Record exact compiler, SDK and lockfile inputs; build all advertised slices.
- [ ] Verify configuration, vault, credential, profile and project-data continuity
      through an upgrade using isolated copies of representative user data.
- [ ] Verify fresh install, first launch, upgrade, uninstall and reinstall on each
      supported OS/architecture. Do not substitute an emulated run for native acceptance.
- [ ] Exercise local terminal/IME/clipboard, SSH host trust and authentication,
      SFTP transfers/conflicts/cancellation, vault recovery and supported sync providers.
- [ ] Check English, system-language fallback, saved language preservation,
      non-Latin input/paths, accessibility and long translated text in the real UI.
- [ ] Verify app signatures, entitlements and notarization/distribution requirements.
- [ ] Generate the final artifact SBOM and bundle all applicable license and NOTICE
      text; inspect what the installed app exposes offline.
- [ ] Record version, build, source commit/tag, OS targets, architecture, sizes,
      SHA-256, known issues and completed/deferred acceptance in release notes.

## Before announcing availability

- [ ] Inspect draft release assets; exclude credentials, internal logs, caches,
      unreviewed screenshots and private symbol archives.
- [ ] Verify downloaded artifacts, signatures and checksums match the accepted candidate.
- [ ] Publish only platforms that passed their gates; label preview channels clearly.
- [ ] Configure verified HTTPS/App Store downloads and actual release notes in the site.
- [ ] Review both privacy translations, mobile privacy content and real website
      hosting/CDN/access-log behavior; then remove the website indexing guard.
- [ ] Enable automatic updates only after matching key/feed/artifact and upgrade
      tests pass; otherwise document manual updates.
- [ ] Obtain explicit authorization for publication as the final action.

See [platform support](platform-support.md), [signing setup](signing-setup.md),
[release supply chain](release-supply-chain.md), and [packaging](../PACKAGING.md).
