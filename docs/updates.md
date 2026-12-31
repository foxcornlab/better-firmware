# Signed GitHub OTA for Better Firmware

Pushing to `main` builds **review artifacts**, not a router update. The router
checks this project's latest stable GitHub release in the background and can
download its signed sysupgrade asset from the **Updates** screen. It will
never reboot or install firmware on its own.

## What's available on the router

![Firmware Updates page showing the check-and-stage control](screenshots/current/updates-light-desktop.png)

For beginner-friendly screenshots of backup, upload and the separate LuCI
confirmation, see the [manual update walkthrough](walkthrough.md#4-manual-update-from-openwrt-or-better-firmware).

| Step | Behavior |
| --- | --- |
| Discover | Check GitHub after boot and every six hours for the latest stable tag. A discovered tag is not yet trusted. |
| Check and stage GitHub update | Fetch the release manifest and detached signature from this repository. Verify them using the build's pinned public key, then enforce the C6 board, target, release sequence, configuration compatibility, exact asset name, size, and validity window. |
| Preflight | Download only the signed sysupgrade asset into temporary storage, check its SHA-256 and size, then run OpenWrt's normal `sysupgrade -T` validation. No flash is written. |
| Review and install | Available only after recovery has been verified and an administrator has enabled installation. Review the version and hash and explicitly confirm. The router rechecks the exact approved bytes, then starts the standard OpenWrt upgrade. |
| Discard | Remove the staged files. A reboot also clears staging. |

The initial stock-to-OpenWrt flash is still a separate operation requiring a
factory image and compatible stock route. OTA never uses a factory image. This
router does not have a guaranteed dual-slot rollback.

### Installation safety gate

New images can discover and stage updates, but installation is locked by
default. Only after verifying a real wired recovery on the exact hardware
(including the correct stock recovery file and procedure) may the administrator
enable installation at the router's root shell:

```sh
umask 077
printf 'recovery-verified-v1\n' > /etc/better-firmware-ota.enabled
chmod 600 /etc/better-firmware-ota.enabled
```

Remove the marker to lock installation again. Do not enable it merely because a
recovery page appeared. Back up settings privately before each upgrade, use
Ethernet and stable power, and keep another internet connection available.
Never use force to bypass a failed compatibility check. A configuration epoch
change requires a separately reviewed migration; the current OTA path rejects it.

## Maintainer release process

1. Open a PR and pass CI. Before building the next release, bump the stable tag
   and the strictly increasing `release_sequence` in `port/ota/version.json`.
   Keep `config_epoch` unchanged only if preserving existing configuration is
   supported. The initial image has a floor of 1 (`v0.2.0`); use a newer
   sequence and tag for its first OTA. Pin the release to the exact tested
   source commit and ImageBuilder inputs.
2. Build the exact Archer C6 profile; save its manifest, CycloneDX BOM, profile
   and checksums. Test the actual candidate on wired hardware, including boot,
   Ethernet, Wi-Fi, PPPoE and recovery. Complete the corresponding-source and
   license review in [NOTICE.md](../NOTICE.md); the basic development source
   handoff is not complete corresponding source. Do not distribute a final
   binary on the basis of simulator or build checks alone.
3. Prepare the release in a new directory. The helper accepts only the
   exact C6 sysupgrade image recorded by that build, and binds it and the
   reviewed source archive to the source commit:

```sh
python3 scripts/prepare-ota-release.py \
  --version port/ota/version.json \
  --profiles artifacts/profiles.json \
  --image /absolute/path/to/the-tested-better-firmware-sysupgrade.bin \
  --source-archive /absolute/path/to/reviewed-corresponding-source.tar.gz \
  --source-commit '<tested 40-character commit>' --output ./release-to-review
```

4. Sign the exact manifest bytes using established OpenWrt `usign` on a
   trusted machine. Verify with `port/ota/release.pub` before publication. The
   private release key is **not** in GitHub, CI artifacts or the firmware. Keep
   it offline, with a private backup. Do not sign arbitrary builds or generate
   replacement keys without a reviewed key rotation plan.

```sh
usign -S -s /private/path/to/release.sec \
  -m release-to-review/better-firmware-ota.json \
  -x release-to-review/better-firmware-ota.json.sig
usign -V -p port/ota/release.pub \
  -m release-to-review/better-firmware-ota.json \
  -x release-to-review/better-firmware-ota.json.sig
```

5. Create a **draft GitHub release** against that exact tag and tested commit.
   Upload the entire prepared set: manifest, signature, exact signed binary
   and corresponding-source archive. Include hardware evidence and known
   issues. Verify the draft assets and have a maintainer approve promotion.
   Once verified, publish it as the latest stable release. Prefer immutable
   releases where the repo supports them. Do not repoint tags, replace signed
   assets, or publish a prerelease as stable to bypass the rollout.
6. Router confirmation is still required to install. After reconnecting, verify
   the new version and real connectivity. A published or uploaded image is
   not proof of successful installation.

Manifest validity is limited to 90 days. If it expires, use a newly reviewed and
signed release rather than editing the JSON or relaxing verification. If the
router clock is wrong, restore correct time before retrying staging.

## Validation

`scripts/test-ota.sh` runs in a networkless, disposable OpenWrt container.
It uses real `usign` and `jsonfilter`, with a fixture for GitHub and a mock
`sysupgrade`. It covers signature failure, wrong target, rollback, expiry,
configuration epoch mismatch, altered image, failed preflight, cancel, locked
installation and exact approved hash checking. These tests do **not** exercise
real downloads, flash, reboot, or recovery on the Archer C6. No physical OTA
is verified until those checks are done on the exact target.
