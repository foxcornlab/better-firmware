# Contributing

This is an unofficial Archer C6 V3 firmware. See the
[hardware test record](docs/validation/archer-c6-us-v3.20.md) for the tested build.
Use the isolated local test fixture for UI work. A successful build does not prove
that flashing is safe.

1. Fork and clone this repository. Run `bash scripts/fetch-source.sh` to fetch the
   exact Cortex source commit. It is a pinned dependency, not a moving branch.
2. Make port changes in `port/files` or `scripts/prepare_overlay.py`. Do not edit
   generated `overlay` files: regeneration replaces them.
3. Run the source checks below. For UI changes, also run the local browser tests
   and attach screenshots at 390px and 1440px. Test internal containers for
   clipping, not just the page's horizontal scroll width.
4. Open a pull request. Describe visible changes, tests, device/revision if tested,
   and remaining limitations. Do not include real ISP credentials or client data.

```sh
python3 -m unittest discover -s preview -p 'test_*.py'
python3 scripts/prepare_overlay.py
python3 scripts/test-unit.py
python3 scripts/test-backend.py
python3 scripts/test-preview.py
python3 scripts/test-interactive.py
```

The last three commands need the local OpenWrt test container. From a clean checkout
with Docker, Python 3, git and bash, start it with `bash scripts/start-preview.sh`
on macOS with the project’s Colima setup, or
`C6_DOCKER_CONTEXT=default bash scripts/start-preview.sh` with a standard Linux
Docker context. The fixture uses the loopback interface only; never expose it
on a public interface. Use test data only. Browser tests
use Python Playwright/Chromium and allow only localhost. The interactive suite
resets simulator settings before and after testing; do not run it during another
person's editing session.

Use documentation credentials and addresses. `.local` is intentionally ignored:
it holds simulator passwords and settings, even though only test values belong
there. Never commit stock router backups, private signing keys, GitHub tokens,
screenshots of real clients, serial numbers or PPPoE account information.

For upstream Cortex changes, follow that repository's AGENTS.md, licenses and
tests. This project tracks its own adaptations separately. Keep kernel/driver
packages from the official C6 profile; never substitute Nokia firmware code.

GitHub Actions builds development artifacts for review. Public OTA releases are
gated by signing, complete corresponding-source packaging and hardware validation;
see [the update design](docs/updates.md).
