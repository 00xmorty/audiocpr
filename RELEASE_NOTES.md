# AudioCPR v0.2.0

- Add `--redact` for numbered device labels in text/JSON and path-free input errors.
- Make saved-input mode strictly offline on macOS and Linux: missing inputs stay unknown rather than querying the host.
- Identify unavailable probes explicitly and discard failed-command partial output.
- Add `input_mode` and `redacted` JSON fields; preserve existing fields.
- Restrict `--process-running` to saved-input analysis.
- Add six regression tests covering privacy, offline isolation, failed probes, and compatibility.

Read-only, no sudo, no process restarts, no audio capture, no telemetry.
Redaction is limited to parsed names and input errors; manually review reports.
Numbered labels are not stable device identifiers. This tool cannot prove that
sound is audible or that hardware/drivers are healthy.
