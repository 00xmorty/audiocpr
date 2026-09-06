# AudioCPR

AudioCPR turns macOS audio-device and `coreaudiod` state into a short troubleshooting report and a safe recovery ladder. It helps separate “no device detected,” “service state unclear,” and app/accessory checks without killing processes or changing settings.

## Run

Requires macOS and Python 3.

```sh
curl -LO https://github.com/00xmorty/audiocpr/releases/latest/download/audiocpr
chmod +x audiocpr
./audiocpr
```

Privacy-conscious JSON output (v0.2.0):

```sh
./audiocpr --redact --json
```

`--redact` replaces device names with `Audio device 1`, etc. in both text
and JSON, and suppresses saved-input paths in read errors. Device count and
service state remain visible. Labels are report-local, not stable device IDs;
do not match numbered labels across snapshots. This is not general-purpose
anonymization: review output before sharing and never upload raw saved inputs.
Omit `--redact` for local diagnosis with original device names.

JSON preserves the v0.1.0 fields and adds `input_mode` (`live`/`saved`) and
`redacted` (boolean). Unavailable probes produce explicit clues; zero device
count in that case does not establish that the Mac has no audio devices.

Saved-output analysis also works on Linux:

```sh
system_profiler SPAudioDataType > audio.txt
launchctl print system/com.apple.audio.coreaudiod > service.txt 2>&1
./audiocpr --system-profiler-file audio.txt --launchctl-file service.txt
```

Providing either saved-input option now guarantees offline analysis: omitted
inputs remain unavailable and no host commands run, even on macOS. Use
`--process-running` only with saved input when you independently observed the
process; it is rejected during live inspection. Both saved files are optional
individually, but providing both gives more complete evidence. Raw saved
outputs may contain private device names; keep them local.

## What it checks

- Device headings reported by `system_profiler SPAudioDataType`
- Whether read-only probes can observe `coreaudiod`
- A manual, reversible recovery sequence for output selection, accessories, apps, and restart

## Safety

- Strictly read-only: no `sudo`, service restart, process kill, preference write, audio capture, network request, or telemetry.
- It prints guidance but never executes recovery actions.
- Review reports before sharing: audio-device names can identify hardware or reveal a custom label.

## Limitations

- AudioCPR does not test whether sound is audible and does not record or play audio.
- A running `coreaudiod` process does not prove the full audio path is healthy.
- `system_profiler` output and service labels can change between macOS versions.
- Device presence does not prove that a cable, dock, display, driver, or application works correctly.
- This safety-first tool intentionally does not restart `coreaudiod`; logout/restart remains a manual last-resort step.

## Development

```sh
bash tests/test.sh
```

MIT licensed.
