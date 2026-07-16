from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock


SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import run  # noqa: E402
import sample_frames  # noqa: E402


class PillowImportRegressionTests(unittest.TestCase):
    def test_discoverable_but_unimportable_pillow_explains_recovery(self):
        private_detail = "/private/runtime/libPillow.dylib: broken extension"
        with mock.patch.object(
            sample_frames.importlib, "import_module", side_effect=OSError(private_detail)
        ):
            with self.assertRaises(SystemExit) as raised:
                sample_frames.load_pillow()

        message = str(raised.exception)
        self.assertIn("setup_runtime.py --recreate", message)
        self.assertNotIn(private_detail, message)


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

    def test_path_excludes_relative_components(self):
        separator = os.pathsep
        absolute_entry = os.path.abspath("safe-bin")
        parent_path = separator.join((".", "relative-bin", absolute_entry))
        with mock.patch.dict(os.environ, {"PATH": parent_path}, clear=True):
            python = Path(sys.executable)
            env = run.child_environment(python)

        self.assertEqual(env["PATH"], f"{python.parent}{separator}{absolute_entry}")


if __name__ == "__main__":
    unittest.main()
