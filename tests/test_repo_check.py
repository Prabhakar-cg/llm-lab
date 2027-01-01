import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "tools"))
import repo_check  # noqa: E402

SHA = "a" * 40
WORKFLOW = f"on: push\npermissions:\n  contents: read\njobs:\n  a:\n    runs-on: ubuntu-24.04\n    steps:\n      - uses: a/b@{SHA} # v1\n"


def notebook(outputs=(), count=None):
    cell = {"cell_type": "code", "source": ["1 + 1"], "metadata": {}, "outputs": list(outputs), "execution_count": count}
    return json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4, "nbformat_minor": 5})


def problems(path, text):
    return repo_check.check_file(path, text.encode())


class RepoCheck(unittest.TestCase):
    def test_file_names(self):
        for bad in (".env", "a/.env.local", "key.pem", "a/id_ed25519", "x.sops.yaml", "model.safetensors", "a/w.pt",
                    "data/train-4096.tokens"):
            self.assertTrue(problems(bad, ""), bad)
        for good in (".env.example", "train.py", "keys.py", "requirements.txt"):
            self.assertFalse(problems(good, ""), good)

    def test_private_details(self):
        # joined here so that this file passes its own check
        for bad in ("10." + "1.2.3", "192." + "168.0.5", "172." + "20.0.1", "100." + "101.2.3", "nas." + "lan",
                    "box.tail1." + "ts.net", "/home/" + "alice/x", "C:\\\\" + "Users\\\\alice"):
            self.assertTrue(problems("a.py", f"x = '{bad}'"), bad)
            self.assertFalse(problems("a.py", f"x = '{bad}'  # repo-check: allow"), bad)
        for good in ("127.0.0.1", "0.0.0.0", "172.15.0.1", "1.10.0.0.1", "8.8.8.8", "/home/jovyan/work", "v10.2.1",
                     "language", "torch.nn.internals"):
            self.assertFalse(problems("a.py", f"x = '{good}'"), good)

    def test_size(self):
        self.assertTrue(problems("a.txt", "x" * (repo_check.MAX_BYTES + 1)))

    def test_notebooks(self):
        self.assertFalse(problems("a.ipynb", notebook()))
        self.assertTrue(problems("a.ipynb", notebook(outputs=[{"output_type": "stream"}])))
        self.assertTrue(problems("a.ipynb", notebook(count=3)))
        self.assertTrue(problems("a.ipynb", "not json"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.ipynb"
            path.write_text(notebook(outputs=[{"output_type": "stream"}], count=3))
            repo_check.clear_notebooks([path])
            self.assertFalse(problems("a.ipynb", path.read_text()))

    def test_only_the_publish_workflow_may_write(self):
        pages = WORKFLOW + "    permissions:\n      pages: write\n      id-token: write\n"
        self.assertFalse(problems(repo_check.PUBLISH, pages))
        self.assertTrue(problems(".github/workflows/a.yml", pages))
        for bad in ("contents: write", "{contents: write}", "permissions: write-all"):
            self.assertTrue(problems(repo_check.PUBLISH, WORKFLOW + f"    {bad}\n"), bad)

    def test_workflows(self):
        path = ".github/workflows/a.yml"
        self.assertFalse(problems(path, WORKFLOW))
        for old, new in ((SHA, "v1"), ("ubuntu-24.04", "self-hosted"), ("ubuntu-24.04", "[self-hosted, linux]"),
                         ("ubuntu-24.04", "${{ vars.RUNNER }}"), ("ubuntu-24.04", ""), ("on: push", "on: pull_request_target"),
                         ("permissions:", "x:"), ("contents: read", "contents: read\nenv:\n  A: ${{ secrets.A }}")):
            self.assertTrue(problems(path, WORKFLOW.replace(old, new)), new)


if __name__ == "__main__":
    unittest.main()
