import os
import sys
import tempfile
import textwrap
import unittest
from subprocess import run, PIPE

SCRIPT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "healthcheck.py"))

def write_file(contents: str) -> str:
    fd, path = tempfile.mkstemp(prefix="urls_", suffix=".txt")
    with os.fdopen(fd, "w") as f:
        f.write(textwrap.dedent(contents).strip() + "\n")
    return path

@unittest.skipUnless(os.path.exists(SCRIPT), "healthcheck.py not found at project root")
class TestHealthcheckCLI(unittest.TestCase):
    def run_cli(self, urls_path: str, timeout: float = 2.0):
        return run(
            [sys.executable, SCRIPT, urls_path, "--timeout", str(timeout)],
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )

    def test_request_should_return_ok_and_failure(self):
        urls = write_file("""
            # sample list
            https://example.com
            http://localhost:9
        """)
        try:
            proc = self.run_cli(urls, timeout=1.5)
            out = proc.stdout.strip().splitlines()
            
            self.assertGreaterEqual(len(out), 3, f"unexpected output:\n{proc.stdout}")
            self.assertRegex(out[0], r"^OK\s+https://example\.com\b")
            self.assertRegex(out[1], r"^FAIL\s+http://localhost:9\b")
            self.assertRegex(out[-1], r"^summary:\s+1 ok,\s+1 fail$")
            self.assertEqual(proc.returncode, 1, f"expected exit code 1, got {proc.returncode}")
        finally:
            os.remove(urls)

    def test_healthy_endpoint_should_return_ok(self):
        urls = write_file("""
            https://example.com
        """)
        try:
            proc = self.run_cli(urls, timeout=2.0)
            out = proc.stdout.strip().splitlines()

            # Only one URL line + summary
            self.assertGreaterEqual(len(out), 2, f"unexpected output:\n{proc.stdout}")

            # First line OK
            self.assertRegex(out[0], r"^OK\s+https://example\.com\b")

            # Summary should report 1 ok, 0 fail
            self.assertRegex(out[-1], r"^summary:\s+1 ok,\s+0 fail$")
            self.assertEqual(proc.returncode, 0)
        finally:
            os.remove(urls)

    def test_no_urls_should_return_2(self):
        urls = write_file("""
            # only comments and blanks

            # still no urls
        """)
        try:
            proc = self.run_cli(urls, timeout=1.0)
            self.assertEqual(proc.returncode, 2, f"expected exit code 2, got {proc.returncode}")
        finally:
            os.remove(urls)

if __name__ == "__main__":
    unittest.main(verbosity=2)