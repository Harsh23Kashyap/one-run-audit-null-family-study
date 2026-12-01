"""Compare a clean rerun directory with the original evaluation run (PROTOCOL.md, "Rerun tolerance").

Rule on the same machine: every u exact, every reported eps (and every other float) within 1e-9,
every count, flag, status, label and seed exact. Timings and wall-clock stamps are excluded.
Imports nothing from src/ or scripts/.

Usage: python validate/compare_rerun.py --a results/runs/eval-1 --b results/runs/rerun-1 [--out results/rerun.json --meta meta.json]
"""
import argparse
import gzip
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPS_TOL = 1e-9
EXCLUDED = {"sim_seconds", "bound_seconds", "seconds", "written_at", "at"}


def load_dir(rel):
    d = os.path.join(PKG, rel)
    out = {}
    for name in sorted(os.listdir(d)):
        if name == ".DS_Store":
            continue
        path = os.path.join(d, name)
        if name.endswith(".json.gz"):
            out[name] = json.loads(gzip.open(path).read())
        elif name.endswith(".jsonl"):
            out[name] = [json.loads(x) for x in open(path) if x.strip()]
        else:
            out[name] = json.load(open(path))
    return out


class Diff:
    def __init__(self):
        self.differences, self.paths = [], set()
        self.n_exact, self.n_float, self.max_float = 0, 0, 0.0
        self.n_u = 0

    def walk(self, a, b, path):
        """path is a tuple: (file name, key or index, ...)."""
        key = path[-1]
        if key in EXCLUDED:
            return
        if isinstance(a, dict) and isinstance(b, dict):
            if set(a) - EXCLUDED != set(b) - EXCLUDED:
                self.differences.append(f"{self.show(path)}: keys differ {sorted(set(a) ^ set(b))}")
                return
            for k in a:
                self.walk(a[k], b[k], path + (k,))
            return
        if isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                self.differences.append(f"{self.show(path)}: length {len(a)} vs {len(b)}")
                return
            for i, (x, y) in enumerate(zip(a, b)):
                self.walk(x, y, path + (i,))
            return
        self.paths.add(self.generic(path))
        if isinstance(a, float) or isinstance(b, float):
            if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
                ok = a == b
            else:
                diff = abs(a - b)
                ok = diff <= EPS_TOL or (math.isinf(a) and a == b)
                self.n_float += 1
                self.max_float = max(self.max_float, diff if math.isfinite(diff) else 0.0)
            if not ok:
                self.differences.append(f"{self.show(path)}: {a!r} vs {b!r}")
            return
        if key == "u":
            self.n_u += 1
        if a != b:
            self.differences.append(f"{self.show(path)}: {a!r} vs {b!r}")
        else:
            self.n_exact += 1

    @staticmethod
    def show(path):
        return path[0] + ":" + "/".join(str(p) for p in path[1:])

    @staticmethod
    def generic(path):
        name = path[0]
        if name.endswith(".receipt.json.gz"):
            name = "<cell>.receipt.json.gz"
        elif name not in ("summary.json", "primary.json", "progress.jsonl"):
            name = "<cell>.json"
        parts = []
        for i, p in enumerate(path[1:]):
            prev = path[i] if i else None
            if isinstance(p, int):
                parts.append("[]")
            elif prev == "per_u":
                parts.append("<u>")
            elif name == "summary.json" and i == 0:
                parts.append("<cell>")
            else:
                parts.append(p)
        return name + ":" + "/".join(parts)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="results/runs/eval-1")
    ap.add_argument("--b", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--meta", default=None, help="JSON with environment and commands for the record")
    a = ap.parse_args(argv)
    A, B = load_dir(a.a), load_dir(a.b)
    d = Diff()
    if sorted(A) != sorted(B):
        d.differences.append(f"file sets differ: only in {a.a}: {sorted(set(A) - set(B))}; only in {a.b}: {sorted(set(B) - set(A))}")
    for name in sorted(set(A) & set(B)):
        d.walk(A[name], B[name], (name,))
    matched = not d.differences
    print(f"files {len(A)} vs {len(B)}; exact leaves {d.n_exact}; float leaves {d.n_float} (largest difference {d.max_float:.3e}); "
          f"u values compared {d.n_u}; differences {len(d.differences)}")
    for x in d.differences[:20]:
        print("DIFF", x)
    if a.out:
        meta = json.load(open(os.path.join(PKG, a.meta))) if a.meta else {}
        rec = {"label": "clean rerun", "environment": meta.get("environment", ""), "commands": meta.get("commands", []),
               "original": a.a, "rerun": a.b,
               "compared": sorted(d.paths), "excluded_fields": sorted(EXCLUDED),
               "tolerances": {"u, counts, flags, statuses, labels, seeds, cell specs": "exact",
                              "every float (eps, theta, predictions, interval ends, p-values, means)": f"absolute {EPS_TOL}"},
               "matched": matched, "differences": d.differences,
               "counts": {"files_original": len(A), "files_rerun": len(B), "exact_leaves": d.n_exact, "float_leaves": d.n_float,
                          "u_values": d.n_u, "largest_float_difference": d.max_float}}
        rec.update({k: v for k, v in meta.items() if k not in rec})
        with open(os.path.join(PKG, a.out), "x") as f:
            json.dump(rec, f, indent=1)
            f.write("\n")
        print("wrote", a.out)
    return 0 if matched else 1


if __name__ == "__main__":
    sys.exit(main())
