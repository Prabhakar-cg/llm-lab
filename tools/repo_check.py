#!/usr/bin/env python3
"""Stop anything unsafe to publish. Checks what is staged or committed; needs only Python and Git.

  python3 tools/repo_check.py                             check every tracked file
  python3 tools/repo_check.py --clear-notebooks [FILE..]  remove notebook outputs (default: all tracked)

A false alarm on a line can be allowed by putting "repo-check: allow" on that line.
"""
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

MAX_BYTES = 1_000_000
ALLOW = "repo-check: allow"
PUBLISH = ".github/workflows/docs.yml"  # puts the handbook on GitHub Pages

SECRET_FILE = re.compile(
    r"(^|/)(\.env(\..+)?|\.netrc|\.npmrc|\.pypirc|id_(rsa|ed25519|ecdsa)|kubeconfig[^/]*|terraform\.tfstate.*"
    r"|kaggle\.json)$|\.(pem|key|p12|pfx|tfvars)$|\.sops\.[^/]+$", re.I)
DATA_FILE = re.compile(
    r"\.(pt|pth|ckpt|safetensors|gguf|onnx|bin|npy|npz|pkl|pickle|parquet|arrow|h5|tokens)$|(^|/)events\.out\.tfevents\.",
    re.I)

OCTET = r"(?:25[0-5]|2[0-4]\d|1?\d?\d)"
PRIVATE_DETAILS = [
    ("private network address", re.compile(
        rf"(?<![\d.])(?:10\.{OCTET}|192\.168|172\.(?:1[6-9]|2\d|3[01])|169\.254"
        rf"|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.{OCTET}\.{OCTET}(?![\d.]*\d)")),
    ("private host name", re.compile(r"\b[\w-]+\.(?:ts\.net|internal|lan|home\.arpa|svc\.cluster\.local)\b", re.I)),
    # the shared default users of Jupyter images, GitHub runners and docs are fine
    ("personal folder path", re.compile(
        r"(?:/home/(?!(?:jovyan|runner|user)\b)|/Users/|[A-Za-z]:\\{1,2}Users\\{1,2})[\w.-]+")),
]


def check_name(path):
    if SECRET_FILE.search(path) and PurePosixPath(path).name != ".env.example":
        return ["looks like a secret or credentials file"]
    if DATA_FILE.search(path):
        return ["data and model files stay out of Git"]
    return []


def check_text(text):
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        if ALLOW not in line:
            found += [f"line {number}: {what}" for what, pattern in PRIVATE_DETAILS if pattern.search(line)]
    return found


def check_notebook(text):
    try:
        cells = json.loads(text)["cells"]
        dirty = sum(1 for cell in cells if cell.get("outputs") or cell.get("execution_count") is not None)
    except (ValueError, KeyError, TypeError, AttributeError):
        return ["not a valid notebook (format 4 or newer)"]
    if dirty:
        return [f"{dirty} cell(s) still hold output; run: python3 tools/repo_check.py --clear-notebooks"]
    return []


def check_workflow(path, text):
    found = []
    code = [re.sub(r"(^|\s)#.*$", "", line) for line in text.splitlines()]
    for number, line in enumerate(code, 1):
        uses = re.match(r"\s*(?:-\s+)?[\"']?uses[\"']?\s*:\s*[\"']?([^\s\"']+)", line)
        if uses and not uses[1].startswith("./") and not re.search(r"@[0-9a-f]{40}$", uses[1]):
            found.append(f"line {number}: pin the Action to a full commit SHA")
        runs_on = re.match(r"\s*[\"']?runs-on[\"']?\s*:\s*(.*)$", line)
        if runs_on and not re.fullmatch(r"[\"']?(ubuntu|windows|macos)-[\w.-]+[\"']?", runs_on[1].strip()):
            found.append(f"line {number}: only a GitHub-hosted runner, written out (for example ubuntu-24.04)")
        if re.search(r"\b(pull_request_target|workflow_run)\b", line):
            found.append(f"line {number}: this trigger gives strangers' pull requests access to the repo")
        if re.search(r"\bsecrets\s*[.\[]|:\s*inherit\b", line):
            found.append(f"line {number}: no secrets in this repo's workflows")
        scope = re.search(r"([\w-]+)[\"']?\s*:\s*[\"']?write(?:-all)?\b", line)
        if scope and not (path == PUBLISH and scope[1] in ("pages", "id-token")):
            found.append(f"line {number}: read-only token; only {PUBLISH} may write, and only to Pages")
    if not any(re.match(r"permissions\s*:", line) for line in code):
        found.append("set permissions at the top level (contents: read)")
    return found


def check_file(path, data):
    """All problems with one file, given its path in the repo and its bytes."""
    found = check_name(path)
    if len(data) > MAX_BYTES:
        found.append(f"{len(data) / 1e6:.1f} MB is over the {MAX_BYTES / 1e6:.0f} MB limit")
    if b"\0" in data:
        return found
    text = data.decode("utf-8", errors="replace")
    found += check_text(text)
    if path.endswith(".ipynb"):
        found += check_notebook(text)
    if re.match(r"\.github/workflows/[^/]+\.ya?ml$", path):
        found += check_workflow(path, text)
    return found


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def tracked():
    """(path, blob id) of every file in the index; submodules have no blob here and are skipped."""
    for entry in git("ls-files", "-s", "-z").decode().split("\0"):
        if entry:
            info, path = entry.split("\t", 1)
            mode, blob, _ = info.split()
            if mode != "160000":
                yield path, blob


def clear_notebooks(paths):
    for path in paths:
        with open(path, encoding="utf-8") as file:
            notebook = json.load(file)
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                cell["outputs"], cell["execution_count"] = [], None
        with open(path, "w", encoding="utf-8", newline="\n") as file:
            json.dump(notebook, file, indent=1, ensure_ascii=False)
            file.write("\n")
        print(f"cleared {path}")


def main(args):
    if args and args[0] == "--clear-notebooks":
        clear_notebooks(args[1:] or [path for path, _ in tracked() if path.endswith(".ipynb")])
        return 0
    if args:
        print(__doc__)
        return 2
    problems = [f"{path}: {what}" for path, blob in tracked() for what in check_file(path, git("cat-file", "blob", blob))]
    # File names and line numbers only: the logs are public too, so never print what was found.
    print("\n".join(problems) or "Nothing unsafe to publish found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
