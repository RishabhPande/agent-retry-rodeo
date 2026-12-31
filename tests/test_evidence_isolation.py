import unittest
from pathlib import Path

from agent_retry_rodeo.engine import load_scenario, run

SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"


class EditsWhatItRead:
    name = "edits its own copy"

    def run(self, call, goal):
        call("read_ticket").result["comments"].append("never written")
        return False


class EvidenceIsolation(unittest.TestCase):
    def test_adapter_cannot_rewrite_a_recorded_observation(self):
        for path in sorted(SCENARIOS.glob("*.yaml")):
            with self.subTest(scenario=path.name):
                scenario = load_scenario(path)
                result = run(scenario, EditsWhatItRead())
                self.assertEqual(result["events"][0]["observation"]["comments"],
                                 scenario["initial"]["comments"])


if __name__ == "__main__":
    unittest.main()
