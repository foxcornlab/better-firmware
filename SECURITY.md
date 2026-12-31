# Reporting security issues

Use GitHub private vulnerability reporting where enabled. Do not post live
credentials, router backups or private keys in issues. Until a private channel
is available, open an issue requesting a private contact without exploit details
or sensitive data.

The simulator is a local development tool, binds to 127.0.0.1, uses synthetic
telemetry and stores test credentials in `.local`. Do not expose it publicly.
It never forwards configuration mutations to an actual router or to Docker.
Only the defined simulated UCI store changes during browser edits.

See the [hardware test record](docs/validation/archer-c6-us-v3.20.md) for the
physically tested build. Checking GitHub does not install an update. Signed OTA
installation is locked until wired recovery is verified and a user approves the
staged image. See [the OTA release gates](docs/updates.md).
