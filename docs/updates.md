# GitHub OTA design and release gates

Repository: https://github.com/foxcornlab/better-firmware

## How code changes become an update

Ordinary contributions are source changes, not router updates:

```sh
git checkout -b fix/describe-the-change
# Edit port/files or the generator; run the documented checks.
git add <reviewed-source-and-doc-files>
git commit -m "Describe the resulting behaviour"
git push -u origin fix/describe-the-change
# Open a pull request against this repository's main branch.
```

The PR describes the problem, final behaviour, tests, screenshots and limitations.
A maintainer reviews it and merges after checks pass. Relevant main changes trigger
the development firmware build; a manual workflow dispatch is also available.
GitHub Actions attaches images/checksums/logs to that run. It does not install
them, and a commit on main is not automatically a stable release.

When the release gates below are complete, a maintainer will select a tested
commit, bump the project version/source pins as needed, create a version tag,
build and sign its exact release assets, prepare a draft with release notes and
hardware results, then approve publication. The router's Check GitHub releases
action discovers published stable releases. Download/staging and installation
will remain separate user actions; current code implements discovery only.
Do not commit firmware binaries, private signing keys or simulator state to git.

No signed production release or release key is configured yet. The instructions
below describe the implementation and review gates still required, not a claim
that pushing a tag today creates a usable OTA update.

## Implemented in 0.2.0-dev

- A Cortex Updates page checks the repository's latest published stable release
  through GitHub's HTTPS API. Checks are cached for five minutes on the router.
  Failure or an empty release list leaves installation unavailable.
- The local simulator has a clearly marked staging/cancel exercise. It does not
  download a real image or demonstrate cryptographic verification.
- GitHub Actions runs source checks and assembles the pinned official C6 profile
  with this port's overlay. Images, manifest, BOM and checksums are uploaded as
  temporary development artifacts, not automatically published OTA releases.
- There is no background installation, remote shell script execution, `-F`
  upgrade, bootloader modification or automatic reboot in the updater.

## Release flow to implement before enabling OTA installation

1. Use explicit version tags, e.g. `v0.2.0-rc1`, and separate release-candidate
   and stable channels. The current GitHub check only discovers stable releases.
2. Pin the OpenWrt release, target, C6 profile, Cortex commit and package inputs.
   Build in a clean Linux environment. Run mapper/backend/UI tests and compare
   all installed custom files against the recorded overlay manifest.
3. Produce a release manifest with schema version, project version, exact source
   commit, OpenWrt release, target, supported board, compatibility version,
   factory/sysupgrade asset names, byte sizes and SHA-256 hashes. Bind the
   manifest to a complete corresponding-source archive and its hash.
4. Sign the exact manifest bytes with OpenWrt's established `usign` tooling.
   Generate and back up a dedicated release key outside this repository. Keep
   its private key in a protected release environment or offline signing setup;
   embed only the public verification key in firmware. No key has been generated
   or configured by this development work. A checksum file alone is insufficient
   authority to install an image.
5. Put signing behind a protected GitHub Environment with a human reviewer.
   Pull requests and ordinary builds must never receive the signing secret.
   Build once; promote those exact tested bytes to a draft release. Publish only
   after hardware/recovery results and source/license packaging are reviewed.
6. Add an on-device staging backend with fixed allowed GitHub release/asset
   destinations. Treat release metadata as untrusted input: no shell evaluation,
   arbitrary URLs or execution. Apply size/time/free-space limits before download.
7. Verify the manifest signature using the embedded key, then verify the staged
   image's byte size and SHA-256. Match the running board, target, version/channel
   policy and compatibility layout. Run standard `sysupgrade -T` on the staged
   image. Reject wrong board, unsigned/changed/truncated files, stale metadata,
   incompatible layout and failed preflight results. Never offer force upgrade.
8. Show release notes, version, signature/preflight results and configuration
   compatibility. Offer a backup download and make the user choose whether to
   keep compatible configuration. A fresh config is required across incompatible
   layout changes; the official C6 image currently warns about swconfig → DSA.
9. Require a separate explicit Install action before invoking standard OpenWrt
   sysupgrade with the already verified local file. Polling/checking/staging must
   never trigger installation. Keep the install endpoint disabled until these
   checks and recovery tests pass on real C6 hardware.
10. Explain disconnection and reconnect timing. Confirm the new version after
    reconnect. This C6 build does not provide Nokia dual-slot rollback: a failed
    flash can require wired recovery. A retained old download is not automatic
    rollback. Test the exact US revision's recovery path before enabling OTA.

## Required validation

Test no release, API rate limit/offline/timeout, prerelease and stable channels,
wrong model, invalid signature, hash/size mismatch, expired manifest, unsupported
schema, incompatible config, insufficient space, power loss/recovery, cancel,
repeat staging, concurrent requests and install authorization. Use known-good
libraries/tooling for verification; do not implement custom cryptography.

Test actual wired upgrades on spare hardware before using the only internet
router. Publish a hardware matrix distinguishing build-only, boot-tested and
upgrade/recovery-tested devices. Never label simulator success as hardware proof.

## Source and license packaging

This repository contains the port, source-fetch pin and build recipe. Cortex is
retrieved from its exact upstream commit with original notices. Before publishing
firmware binaries as GitHub releases, provide required corresponding sources for
the exact OpenWrt kernel, packages, patches and build scripts, including source
dependencies and licenses. A Cortex-only archive or ImageBuilder alone does not
establish that requirement. Development artifacts are not a finished OTA channel.

## Ownership and maintenance

Protect main and release tags, require passing checks and review, keep signing
secrets out of fork workflows, and rotate keys using a documented trusted update
path. Do not delete or silently replace released images; issue a new version and
mark a bad release withdrawn. Record upstream security fixes and package changes
in release notes. Standard OpenWrt ASU cannot be assumed to preserve this overlay;
the project build must include it in every release.
