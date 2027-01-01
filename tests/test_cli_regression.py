from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from promptlab.cli import main

class MembershipTests(unittest.TestCase):
    def test_replaced_cases_change_diff_even_with_identical_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp, name) for name in ("before", "after")]
            for p in paths:
                p.write_text(json.dumps({"results": [{"id": p.name, "output": "ok"}]}))
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["diff", *map(str, paths)]), 1)
            changes = json.loads(out.getvalue())["changes"]
            self.assertEqual({c["id"]: c["kind"] for c in changes},
                             {"before": "removed", "after": "added"})
