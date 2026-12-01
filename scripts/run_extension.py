"""Evaluation runner for PROTOCOL.md. Checks the seal, then runs every cell in the sealed config.

Usage: python scripts/run_extension.py --out results/runs/eval-1 [--only CELL_ID ...] [--check-only]
Refuses to start if any sealed file changed, if the seal does not cover the code it runs,
or if the output directory already exists.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

from famaudit import runio  # noqa: E402

CONFIG = "scripts/extension_config.json"
MUST_BE_SEALED = ["PROTOCOL.md", "scripts/run_extension.py", CONFIG, "environment/uv.lock",
                  "src/famaudit/pairs.py", "src/famaudit/tail.py", "src/famaudit/search.py",
                  "src/famaudit/simulate.py", "src/famaudit/steinke.py", "src/famaudit/cells.py",
                  "src/famaudit/analysis.py", "src/famaudit/stats.py", "src/famaudit/runio.py"]


def seal_problems(pkg):
    problems = runio.check_seal(pkg)
    if not problems:
        with open(os.path.join(pkg, "results", "freeze.json")) as f:
            sealed = json.load(f)["files"]
        problems += [f"not sealed: {rel}" for rel in MUST_BE_SEALED if rel not in sealed]
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", default=PKG)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args(argv)

    problems = seal_problems(a.pkg)
    if problems:
        print("refusing to run: seal check failed", *problems, sep="\n  ", file=sys.stderr)
        return 3
    out = os.path.join(a.pkg, a.out)
    if os.path.exists(out):
        print(f"refusing to run: {a.out} exists; results are never overwritten", file=sys.stderr)
        return 4
    if a.check_only:
        print("seal ok; output path free")
        return 0

    from famaudit.analysis import primary_decision
    from famaudit.cells import run_cell

    with open(os.path.join(a.pkg, CONFIG)) as f:
        cfg = json.load(f)
    runio.make_run_dir(out)
    progress = os.path.join(out, "progress.jsonl")
    runio.append_progress(progress, {"event": "start", "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "config": CONFIG})
    summaries = {}
    for index, cell in enumerate(cfg["cells"]):
        if a.only and cell["id"] not in a.only:
            continue
        t = time.time()
        try:
            summary, audits, per_u = run_cell(cell, cfg["base_seed"], index, cfg["audits_per_cell"], cfg["families"])
        except Exception as exc:  # kept, never retried silently
            runio.append_progress(progress, {"event": "cell_failed", "cell": cell["id"], "error": repr(exc)})
            raise
        record = {"summary": summary, "audits": audits, "per_u": per_u}
        with runio.open_new(os.path.join(out, f"{cell['id']}.json")) as f:
            json.dump(record, f)
        runio.write_receipt(os.path.join(out, f"{cell['id']}.receipt.json.gz"),
                            {"cell": cell, "cell_index": index, "base_seed": cfg["base_seed"],
                             "seconds": round(time.time() - t, 3), "result": record})
        summaries[cell["id"]] = summary
        runio.append_progress(progress, {"event": "cell_done", "cell": cell["id"], "seconds": round(time.time() - t, 2)})
        if cell["id"] == cfg["primary"]["cell"]:
            fam, ctrl = cfg["primary"]["family"], cfg["primary"]["control"]
            decision = primary_decision(audits, per_u, fam, ctrl, summary["families"][fam].get("predicted_exceedance"))
            with runio.open_new(os.path.join(out, "primary.json")) as f:
                json.dump(decision, f, indent=1)
            print("primary:", decision["decision"], flush=True)
    with runio.open_new(os.path.join(out, "summary.json")) as f:
        json.dump(summaries, f, indent=1)
    runio.append_progress(progress, {"event": "end", "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
