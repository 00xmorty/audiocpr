"""Synthetic fixtures only; never collect or publish host logs."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

APP = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'audiocpr'))
MAIN = APP['main']
AUDIO = 'Audio:\n    Devices:\n        Example Private Headset:\n          Manufacturer: Example\n'


class PrivacyTests(unittest.TestCase):
    def invoke(self, args, run=None, system='Darwin'):
        out, err = io.StringIO(), io.StringIO()
        runner = run or (lambda cmd: (_ for _ in ()).throw(AssertionError('unexpected probe')))
        with patch.dict(MAIN.__globals__, run=runner), patch('sys.argv', ['audiocpr', *args]), patch('platform.system', return_value=system), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = MAIN()
        return code, out.getvalue(), err.getvalue()

    def test_redaction_and_offline_isolation_on_both_platforms(self):
        with tempfile.TemporaryDirectory() as tmp:
            audio = Path(tmp) / 'audio.txt'
            audio.write_text(AUDIO)
            for system in ('Darwin', 'Linux'):
                for json_mode in (False, True):
                    args = ['--system-profiler-file', str(audio), '--redact']
                    code, out, err = self.invoke(args + (['--json'] if json_mode else []), system=system)
                    self.assertEqual(code, 0)
                    self.assertEqual(err, '')
                    self.assertNotIn('Example Private Headset', out)
                    self.assertIn('Audio device 1', out)
                    if json_mode:
                        report = json.loads(out)
                        self.assertEqual(report['device_count'], 1)
                        self.assertEqual(report['coreaudiod_state'], 'unknown')
                        self.assertEqual(report['input_mode'], 'saved')
                        self.assertTrue(report['redacted'])

    def test_service_only_is_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = Path(tmp) / 'service.txt'
            service.write_text('state = waiting\n')
            code, out, _ = self.invoke(['--launchctl-file', str(service), '--json'])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)['coreaudiod_state'], 'loaded-not-running')
            self.assertIn('input unavailable', out)

    def test_redacted_error_hides_input_path(self):
        code, out, err = self.invoke(['--system-profiler-file', 'missing-private-fixture', '--redact'])
        self.assertEqual(code, 2)
        self.assertEqual(out, '')
        self.assertEqual(err, 'audiocpr: cannot read saved input\n')

    def test_failed_probe_ignores_partial_output(self):
        def run(cmd):
            if cmd[0] == 'system_profiler':
                return 1, AUDIO
            if cmd[0] == 'launchctl':
                return 1, 'state = running'
            return 1, ''
        code, out, _ = self.invoke(['--json'], run=run)
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertEqual(report['device_count'], 0)
        self.assertEqual(report['coreaudiod_state'], 'unknown')
        self.assertIn('not evidence of absence', out)

    def test_live_hint_rejected(self):
        code, _, err = self.invoke(['--process-running'])
        self.assertEqual(code, 2)
        self.assertIn('requires saved input', err)

    def test_unredacted_names_and_fixture_hint_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            audio = Path(tmp) / 'audio.txt'
            audio.write_text(AUDIO)
            code, out, _ = self.invoke(['--system-profiler-file', str(audio), '--process-running', '--json'])
            self.assertEqual(code, 0)
            report = json.loads(out)
            self.assertEqual(report['audio_devices'], ['Example Private Headset'])
            self.assertEqual(report['coreaudiod_state'], 'running')
            self.assertFalse(report['redacted'])


if __name__ == '__main__':
    unittest.main()
