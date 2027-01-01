"""The numbers on the handbook's pages, made again by the code they came from."""
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "next_character"))
import demo  # noqa: E402
import run  # noqa: E402


def page(name):
    return (ROOT / "docs" / name).read_text(encoding="utf-8")


class HandbookNumbers(unittest.TestCase):
    def test_parameter_count(self):
        code = re.search(r"```python\n(.*?)```", page("learn/five-million-numbers.md"), re.S)[1]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(code, {})  # our own page
        self.assertEqual(out.getvalue().split(), re.findall(r"# ([\d,]+)", code))

    def test_next_character_table(self):
        text = run.load()
        cut = int(len(text) * 0.9)
        train, test = text[:cut], text[cut:]
        shown = page("experiments/next-character.md").replace("*", "")
        for length in range(run.LONGEST + 1):
            table = run.count(train, length)
            losses = [run.loss(table, part, length, len(set(text))) for part in (train, test)]
            self.assertIn(f"| {length} | {losses[0]:.2f} | {losses[1]:.2f} | {len(table):,} |", shown)

    def test_animations(self):
        saved = {path.name: path.read_bytes() for path in demo.OUT.glob("*.json")}
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            real, demo.OUT = demo.OUT, Path(folder)
            try:
                demo.main()
                self.assertEqual(saved, {path.name: path.read_bytes() for path in Path(folder).iterdir()})
            finally:
                demo.OUT = real

    def test_walks_have_one_frame_for_each_step(self):
        frames = json.loads((ROOT / "docs" / "data" / "walks.json").read_text(encoding="utf-8"))
        text = page("learn/how-language-models-work.md")
        for name, steps in re.findall(r'data-frames="(\w+)" markdown>\n(.*?)</div>', text, re.S):
            self.assertEqual(len(re.findall(r"^\d+\. ", steps, re.M)), len(frames[name]), name)


if __name__ == "__main__":
    unittest.main()
