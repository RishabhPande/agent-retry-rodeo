import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

AGENT = """from pathlib import Path

class Agent:
    name = "marker"

    def run(self, call, goal):
        Path(__file__).with_name("ran").touch()
        return False

def create_agent():
    return Agent()
"""


class OutputPath(unittest.TestCase):
    def test_unusable_output_stops_before_the_agent_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = Path(tmp, "agent.py")
            agent.write_text(AGENT, encoding="utf-8")
            taken = Path(tmp, "taken")
            taken.write_text("keep me", encoding="utf-8")
            env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
            for output in (taken, taken / "below"):
                with self.subTest(output=output.name):
                    done = subprocess.run(
                        [sys.executable, "-m", "agent_retry_rodeo.cli", "run",
                         "--scenarios", str(ROOT / "scenarios"),
                         "--agent", str(agent), "--output", str(output)],
                        capture_output=True, text=True, env=env, timeout=60)
                    self.assertEqual(done.returncode, 2, done.stderr)
                    self.assertIn("Cannot use output folder", done.stderr)
                    self.assertFalse(Path(tmp, "ran").exists())
            self.assertEqual(taken.read_text(encoding="utf-8"), "keep me")


if __name__ == "__main__":
    unittest.main()
