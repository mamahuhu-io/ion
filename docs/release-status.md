# Release status and availability

The source tree contains desktop and mobile implementations plus packaging and
update infrastructure. Source version metadata and successful builds do not
establish a stable public release or a store listing.

## Authoritative records

- [Platform support](platform-support.md) defines source scope and acceptance gates.
- [CHANGELOG](../CHANGELOG.md) records source milestones and unreleased changes.
- [Website download configuration](../website/src/data/site.ts) contains reviewed
  platform download URLs. An empty list offers setup guidance only.
- Published release notes must identify the exact version, build, commit, date,
  architectures, checksums, known issues and completed candidate acceptance.

Check the [project Releases page](https://github.com/mamahuhu-io/Ion/releases)
for available versions and the [installation guide](installation.md) for package
selection, verification and updates. A repository can exist before it has any
release assets. An empty website download list does not establish that no
release exists elsewhere; validate the repository, publisher and artifacts
before adding a download link or announcing availability.

The website listing and the updater feed are separate channels. Packages built
from another repository use that repository's embedded update configuration;
adding a website link does not migrate existing installations.

## Platform channels

| Platform      | Source/distribution capability                                                | Website download listing                 |
| ------------- | ----------------------------------------------------------------------------- | ---------------------------------------- |
| macOS         | Native terminal; signed/notarized ZIP and DMG tooling; Sparkle updates        | Not configured                           |
| Windows       | WinUI terminal; current-user EXE/portable ZIP; signed update metadata | Not configured                           |
| iPhone/iPad   | Preview remote SSH client; archive/export tooling                             | No verified App Store or TestFlight link |
| Android       | Remote SSH client; signed universal APK workflow; manual APK upgrades | Not configured                           |
| Linux/FreeBSD | GTK source and packaging definitions; native acceptance required              | No validated Ion binary channel          |

Before connecting a channel, complete the [release checklist](release-checklist.md),
validate the downloaded artifacts and match their publisher/signing configuration.
Review both website languages together. Keep unverified download links absent and
website indexing protection enabled until deployment and policy review are complete.

## Updates and older installations

A configured build can use its embedded trusted repository and public key to
check for updates. This is independent of whether this website lists downloads.
Do not replace existing signing identities, reset build numbers or change an
installed client's update feed merely to align documentation. Verify real
old-to-new installation, data continuity and platform UI before announcing an
upgrade path. See [release configuration](github-release-updates.md).
