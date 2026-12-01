"""Write-once outputs, seal checks and receipts for the runners.

Same rules as the toolkit's prt.integrity (exclusive-create outputs, sha256 seal in
results/freeze.json), kept here so the package runs without the toolkit.
"""
import gzip
import hashlib
import json
import os
import platform
import sys
import time


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_seal(pkg, seal_rel="results/freeze.json"):
    """List of problems; empty when every sealed file still has its sealed hash."""
    path = os.path.join(pkg, seal_rel)
    if not os.path.exists(path):
        return [f"no seal at {seal_rel}"]
    with open(path) as f:
        record = json.load(f)
    problems = []
    for rel, digest in record.get("files", {}).items():
        p = os.path.join(pkg, rel)
        if not os.path.exists(p):
            problems.append(f"missing: {rel}")
        elif sha256_file(p) != digest:
            problems.append(f"changed: {rel}")
    if not record.get("files"):
        problems.append("seal lists no files")
    return problems


def make_run_dir(path):
    """Create a new run directory; refuse if it exists, so first results are never overwritten."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    os.mkdir(path)
    return path


def open_new(path, mode="x"):
    return open(path, mode)


def write_receipt(path, record):
    """One gzip JSON receipt per expensive computation; exclusive create."""
    record = dict(record)
    record.setdefault("python", sys.version.split()[0])
    record.setdefault("platform", platform.platform())
    record.setdefault("written_at", time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    with open(path, "xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        gz.write(json.dumps(record, sort_keys=True).encode())


def append_progress(path, record):
    with open(path, "a") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
