from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock


SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import run
import sample_frames


class PillowImportRegressionTests(unittest.TestCase):
    def test_discoverable_but_unimportable_pillow_explains_recovery(self):
        with mock.patch.object(sample_frames.importlib, "import_module", side_effect=OSError("broken extension")):
            with self.assertRaisesRegex(SystemExit, "setup_runtime.py --recreate"):
                sample_frames.load_pillow()


class ProcessEnvironmentTests(unittest.TestCase):
    def test_allowlist_preserves_documented_network_and_temp_settings(self):
        parent = {
            "PATH": "",
            "TMPDIR": "/managed/tmp",
            "HTTPS_PROXY": "http://proxy.example.test:8080",
            "SSL_CERT_FILE": "/managed/ca.pem",
            "UNRELATED_SECRET": "do-not-forward",
        }
        with mock.patch.dict(os.environ, parent, clear=True):
            python = Path(sys.executable)
            env = run.child_environment(python)

        self.assertEqual(env["PATH"], str(python.parent))
        self.assertEqual(env["TMPDIR"], "/managed/tmp")
        self.assertEqual(env["HTTPS_PROXY"], "http://proxy.example.test:8080")
        self.assertEqual(env["SSL_CERT_FILE"], "/managed/ca.pem")
        self.assertNotIn("UNRELATED_SECRET", env)

    def test_path_has_no_empty_components(self):
        separator = os.pathsep
        with mock.patch.dict(os.environ, {"PATH": f"{separator}/usr/bin{separator}{separator}/bin{separator}"}, clear=True):
            python = Path(sys.executable)
            env = run.child_environment(python)

        self.assertEqual(env["PATH"], f"{python.parent}{separator}/usr/bin{separator}/bin")


if __name__ == "__main__":
    unittest.main()
