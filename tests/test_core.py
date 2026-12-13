import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from promptlab.core import check_output, diff_reports, render_template, run_cases, unified_diff

class PromptTests(unittest.TestCase):
    def test_template(self):
        self.assertEqual(render_template("Hi {{name}}", {"name":"Paul"}), "Hi Paul")
        with self.assertRaises(KeyError):
            render_template("{{missing}}", {})

    def test_cases_and_diff(self):
        report = run_cases([{"id":"a","template":"x","response":"ok","exact":"ok"}])
        self.assertEqual(report["passed"], 1)
        self.assertIn("-old", unified_diff("old", "new"))
        changed = diff_reports({"results":[{"id":"a","output":"old"}]}, {"results":[{"id":"a","output":"new"}]})
        self.assertEqual(changed["changed"], 1)

if __name__ == "__main__":
    unittest.main()
