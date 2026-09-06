#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/audio.txt" <<'EOF'
Audio:

    Devices:

        MacBook Pro Speakers:

          Default Output Device: Yes

        USB Audio DAC:

          Manufacturer: Example
EOF
cat > "$tmp/service.txt" <<'EOF'
service = com.apple.audio.coreaudiod
state = running
EOF
python3 -m py_compile audiocpr
python3 audiocpr --system-profiler-file "$tmp/audio.txt" --launchctl-file "$tmp/service.txt" > "$tmp/report.txt"
grep -q 'coreaudiod: running' "$tmp/report.txt"
grep -q 'Audio device headings: 2' "$tmp/report.txt"
grep -q 'USB Audio DAC' "$tmp/report.txt"
grep -q 'Nothing was changed' "$tmp/report.txt"
python3 audiocpr --system-profiler-file "$tmp/audio.txt" --launchctl-file "$tmp/service.txt" --json > "$tmp/report.json"
python3 - "$tmp/report.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1], encoding='utf-8'))
assert r['read_only'] is True
assert r['coreaudiod_state'] == 'running'
assert r['device_count'] == 2
assert r['audio_devices'] == ['MacBook Pro Speakers', 'USB Audio DAC']
PY
python3 audiocpr --version | grep -q '0.2.0'
python3 -m unittest discover -s tests -p 'test_*.py' -v
echo 'PASS: syntax, fixture parser, JSON, safety smoke, privacy and offline isolation'
