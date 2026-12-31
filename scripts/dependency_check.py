#!/usr/bin/env python3
"""Check that each sample's dependencies still resolve and build.

Used by .github/workflows/dependency-check.yml. Two subcommands:

  plan [--all] [--changed-from FILE]
      Reads the sample folders registered in .github/dependabot.yml, picks the ones whose
      manifests changed (or all of them), and writes a job matrix to $GITHUB_OUTPUT.

  run KIND DIRECTORY
      Runs the check for one folder. KIND is pip, npm, or maven:
        pip    pip install --dry-run for every *requirements*.txt in the folder
        npm    npm ci when a lockfile exists, otherwise a lockfile-only resolution
        maven  mvn test-compile (each sub-module is built separately when the parent pom
               lists no <modules>)

Standard library only; it runs on the stock GitHub-hosted runner.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Folders registered in dependabot.yml whose check can't run in CI, with the reason.
# Remove an entry when the underlying problem is fixed.
SKIP = {
    "/gremlin/ogma-neptune": "depends on @linkurious/ogma, which is only on Linkurious's private registry",
    "/gremlin/chatbot-full-stack-application/code/web-ui/neptune-chatbot": "does not install: React 19 conflicts with Material-UI v4",
}

PIP_MANIFESTS = re.compile(r".*requirements.*\.txt$|^pyproject\.toml$|^poetry\.lock$|^\.python-version$")
NPM_MANIFESTS = {"package.json", "package-lock.json"}
SHARED_FILES = {
    ".github/dependabot.yml",
    ".github/workflows/dependency-check.yml",
    "scripts/dependency_check.py",
}

ECOSYSTEM_KIND = {"pip": "pip", "npm": "npm", "maven": "maven"}


def registered_folders():
    """(kind, directory) pairs from dependabot.yml, in file order."""
    pairs, eco = [], None
    with open(os.path.join(ROOT, ".github", "dependabot.yml")) as f:
        for line in f:
            m = re.match(r'\s*- package-ecosystem:\s*"([^"]+)"', line)
            if m:
                eco = m.group(1)
                continue
            m = re.match(r'\s*directory:\s*"([^"]+)"', line)
            if m and eco in ECOSYSTEM_KIND:
                pairs.append((ECOSYSTEM_KIND[eco], m.group(1)))
    return pairs


def python_version(directory):
    """Python the folder declares, the same way Dependabot reads it."""
    base = os.path.join(ROOT, directory.lstrip("/"))
    path = os.path.join(base, ".python-version")
    if os.path.exists(path):
        m = re.match(r"\s*(\d+\.\d+)", open(path).read())
        if m:
            return m.group(1)
    path = os.path.join(base, "pyproject.toml")
    if os.path.exists(path):
        text = open(path).read()
        m = re.search(r'requires-python\s*=\s*"[^"\d]*(\d+\.\d+)', text) or re.search(
            r'^python\s*=\s*"[^"\d]*(\d+\.\d+)', text, re.M
        )
        if m:
            return m.group(1)
    sys.exit(f"::error::{directory} declares no Python version (add a .python-version file)")


def touches(kind, directory, path):
    """True if a changed file is a dependency manifest of the folder."""
    prefix = directory.lstrip("/")
    name = os.path.basename(path)
    here = os.path.dirname(path) == prefix
    if kind == "pip":
        return here and bool(PIP_MANIFESTS.match(name))
    if kind == "npm":
        return here and name in NPM_MANIFESTS
    if kind == "maven":
        return path.startswith(prefix + "/") and name == "pom.xml" and "node_modules" not in path
    return False


def plan(args):
    changed = []
    if args.changed_from:
        changed = [l.strip() for l in open(args.changed_from) if l.strip()]
    everything = args.all or any(p in SHARED_FILES for p in changed)
    jobs = []
    for kind, directory in registered_folders():
        if not everything and not any(touches(kind, directory, p) for p in changed):
            continue
        if directory in SKIP:
            print(f"::warning::Skipping {directory}: {SKIP[directory]}")
            continue
        job = {"name": f"{kind}:{directory}", "kind": kind, "dir": directory}
        if kind == "pip":
            job["python"] = python_version(directory)
        jobs.append(job)
    print(f"{len(jobs)} folder(s) to check")
    for j in jobs:
        print("  ", j["name"])
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"matrix={json.dumps({'include': jobs})}\n")
            f.write(f"count={len(jobs)}\n")


def sh(cmd, cwd, timeout=None):
    print(f"$ {' '.join(cmd)}   (in {os.path.relpath(cwd, ROOT)})", flush=True)
    try:
        subprocess.run(cmd, cwd=cwd, check=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        sys.exit(f"::error::timed out after {timeout}s. For pip this usually means the "
                 "resolver is backtracking because two pins conflict. Look at the last "
                 "'Collecting' lines above to see which packages are involved.")


def run_pip(base):
    files = sorted(glob.glob(os.path.join(base, "*requirements*.txt")))
    if not files:
        sys.exit("::error::no requirements files found")
    for path in files:
        sh([sys.executable, "-m", "pip", "install", "--dry-run", "--ignore-installed",
            "-r", os.path.basename(path)], base, timeout=600)


def run_npm(base):
    flags = ["--ignore-scripts", "--no-audit", "--no-fund"]
    if os.path.exists(os.path.join(base, "package-lock.json")):
        sh(["npm", "ci", *flags], base)
    else:
        sh(["npm", "install", "--package-lock-only", *flags], base)


def run_maven(base):
    mvn = ["mvn", "-B", "-ntp", "test-compile"]
    pom = open(os.path.join(base, "pom.xml")).read()
    if "<modules>" in pom:
        sh(mvn, base)
        return
    sh(mvn, base)
    for sub in sorted(os.listdir(base)):
        d = os.path.join(base, sub)
        if os.path.isfile(os.path.join(d, "pom.xml")):
            sh(mvn, d)


def run(args):
    base = os.path.join(ROOT, args.directory.lstrip("/"))
    {"pip": run_pip, "npm": run_npm, "maven": run_maven}[args.kind](base)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("plan")
    pl.add_argument("--all", action="store_true", help="check every registered folder")
    pl.add_argument("--changed-from", help="file listing changed paths, one per line")
    pl.set_defaults(fn=plan)
    r = sub.add_parser("run")
    r.add_argument("kind", choices=sorted(ECOSYSTEM_KIND.values()))
    r.add_argument("directory")
    r.set_defaults(fn=run)
    args = p.parse_args()
    try:
        args.fn(args)
    except subprocess.CalledProcessError as e:
        sys.exit(f"::error::command failed with exit code {e.returncode}")


if __name__ == "__main__":
    main()
