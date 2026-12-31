# Build Better Firmware

`bash scripts/fetch-source.sh` retrieves Cortex commit
`87d3c976cd79a0d068c232b141f03d5b40533a49`. The complete port adaptations live
in `scripts/prepare_overlay.py` and `port/files`; `overlay` is generated.
The Nokia firmware/kernel/installer is not used.

```sh
bash scripts/fetch-source.sh
python3 scripts/fetch-imagebuilder.py
python3 scripts/prepare_overlay.py
docker build --platform linux/amd64 -f Dockerfile.builder -t c6-builder .
docker run --rm --platform linux/amd64 -v "$PWD:/project" c6-builder bash /project/scripts/build-image.sh
```

Build in Linux storage, not a case-insensitive macOS build directory. The Docker
recipe keeps build output inside the Linux container and copies final images
into `artifacts`. Repeated local builds may use a named volume owned by uid 1000.
The source checks workflow runs on pushes/PRs. The firmware workflow builds
review artifacts on relevant main changes or manual dispatch. It does not publish
or install OTA releases.

Outputs include factory/sysupgrade images, package manifest, CycloneDX BOM,
profiles, SHA-256 checksums and the custom file manifest. Feeds can change over
time; a pinned ImageBuilder alone does not guarantee future bit-identical builds.
Record the exact package inputs for a release. Factory and sysupgrade formats
serve different installation stages; a successful build is not stock firmware
acceptance proof. No flash command is executed by these workflows.

Keep both image formats within the official profile size limit. Image size is
not a measurement of runtime RAM or network performance. Local build results
are under `reports`; GitHub Actions attaches results to its build runs.

## Test and contribute

Read [CONTRIBUTING.md](../CONTRIBUTING.md). Core host checks:

```sh
python3 -m unittest discover -s preview -p 'test_*.py'
python3 scripts/prepare_overlay.py
python3 scripts/test-unit.py
```

With the preview running and Python Playwright/Chromium installed, also run
`python3 scripts/test-preview.py` and `python3 scripts/test-interactive.py`.
The interactive suite exercises edits and reload persistence, update staging,
and dashboard/settings layout from 320 to 1440 pixels. It resets demo state.
`test-backend.py` compiles installed ucode, checks JS syntax and stages/reverts a
container-only test UCI interface. `verify-image.py` extracts and checks the
actual firmware; it expects the named local builder container used in development.
Backend/image checks currently use the original Mac's named Docker context.
See [recorded development validation](validation/) and the known-issues file
for actual results, including the responsive failure.

Before installation, verify your exact revision, use wired access and have an
alternate internet connection and stock recovery plan. Read the
[hardware test record](validation/archer-c6-us-v3.20.md) for the tested unit
and remaining checks. Do not force an upgrade or assume old configuration can
be imported across swconfig-to-DSA migration.
