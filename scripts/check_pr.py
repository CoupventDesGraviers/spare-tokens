#!/usr/bin/env python3
"""CI judge for pull requests.

Accepts a PR automatically (check passes) only if:
  - it touches nothing but problems/*/results/*.json and problems/*/NOTES.md,
  - every changed result strictly beats the version on the base branch (verifier),
  - NOTES.md changes are pure additions (append-only log).
Anything else fails with "needs maintainer review".

Usage: check_pr.py BASE_REF   (run from the repo root, base branch fetched)
"""
import re
import subprocess
import sys
import tempfile

RESULT = re.compile(r"^problems/([^/]+)/results/[^/]+\.json$")
NOTES = re.compile(r"^problems/([^/]+)/NOTES\.md$")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    base = sys.argv[1]
    changed = [l.split("\t") for l in git("diff", "--name-status", f"{base}...HEAD").splitlines()]
    ok = True
    for status, *paths in changed:
        path = paths[-1]
        if m := RESULT.match(path):
            if status != "M":
                print(f"FAIL {path}: new or deleted result files need maintainer review")
                ok = False
                continue
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                f.write(git("show", f"{base}:{path}"))
                old = f.name
            # always judge with the verifier from the base branch, never the PR's copy
            with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
                f.write(git("show", f"{base}:problems/{m.group(1)}/verify.py"))
                verifier = f.name
            r = subprocess.run([sys.executable, verifier, path, "--against", old],
                               capture_output=True, text=True)
            print(f"{'PASS' if r.returncode == 0 else 'FAIL'} {path}\n{r.stdout}")
            ok &= r.returncode == 0
        elif NOTES.match(path):
            diff = git("diff", f"{base}...HEAD", "--", path)
            removed = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
            if removed:
                print(f"FAIL {path}: NOTES.md is append-only, lines were removed or edited")
                ok = False
            else:
                print(f"PASS {path}: notes appended")
        else:
            print(f"FAIL {path}: outside results/ and NOTES.md, needs maintainer review")
            ok = False
    print("\nVERDICT:", "ACCEPTABLE" if ok else "NEEDS MAINTAINER REVIEW")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
