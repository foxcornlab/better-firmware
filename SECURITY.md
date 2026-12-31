# Reporting security issues

Use GitHub private vulnerability reporting where enabled. Do not post live
credentials, router backups or private keys in issues. Until a private channel
is available, open an issue requesting a private contact without exploit details
or sensitive data.

The simulator is a local development tool, binds to 127.0.0.1, uses synthetic
telemetry and stores test credentials in `.local`. Do not expose it publicly.
It never forwards configuration mutations to an actual router or to Docker.
Only the defined simulated UCI store changes during browser edits.

Firmware builds are experimental and untested on physical hardware. OTA checks
are informational. Firmware installation is not implemented by the GitHub-check
backend. See the release gates in `docs/updates.md`.
