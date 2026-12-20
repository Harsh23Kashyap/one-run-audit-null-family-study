"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import shutil

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = os.path.join(PKG, "website")
OUT = os.path.join(SITE, "public", "data.json")
RUN = "results/runs/eval-1"
VALIDATION = "results/eval-1-validation.json"
FAMILIES = ("gdp", "four_atom", "laplace")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validations():
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        rec = load(f"results/{name}")
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    return load(VALIDATION)


def project_cell(rel, report_cell):
    rec = load(rel)
    summary = rec["summary"]
    spec = summary["cell"]
    audits = rec["audits"]
    assert [a["audit"] for a in audits] == list(range(len(audits))), f"{rel}: audits out of order"
    per_u = {}
    for u, entry in rec["per_u"].items():
        per_u[u] = {fam: [entry[fam]["eps"], entry[fam]["exceeds"], entry[fam]["status"]] for fam in FAMILIES}
        per_u[u]["steinke"] = entry["steinke"]["eps"]
    families = {}
    for fam in FAMILIES:
        s, r = summary["families"][fam], report_cell["families"][fam]
        families[fam] = {
            "exceed_count": s["exceed_count"],
            "critical_u": s.get("critical_u"),
            "predicted_exceedance": s.get("predicted_exceedance"),
            "predicted_99_counts": r.get("predicted_99_counts"),
            "mean_over_true": r["mean_over_true"],
        }
    return {
        "id": spec["id"], "mechanism": spec["mechanism"], "params": spec["params"], "n": spec["n"], "r": spec["r"],
        "delta": spec["delta"], "rule": spec["rule"], "true_eps": summary["true_eps"], "n_audits": summary["n_audits"],
        "base_seed": summary["base_seed"], "cell_index": summary["cell_index"], "source": rel, "source_sha256": sha256(os.path.join(PKG, rel)),
        "u": [a["u"] for a in audits], "per_u": per_u, "families": families,
        "mcnemar_gdp_vs_four_atom": report_cell["mcnemar_gdp_vs_four_atom"],
    }


def main():
    validation = check_validations()
    report = load(f"{RUN}.report.json")
    report_cells = {c["id"]: c for c in report["cells"]}
    cells = []
    for c in report["cells"]:
        rel = f"{RUN}/{c['id']}.json"
        assert rel in validation["inputs"], f"{rel} is not a validated input"
        cells.append(project_cell(rel, report_cells[c["id"]]))
    cells.sort(key=lambda c: c["cell_index"])
    claims = load("claims.json")["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "run": RUN,
        "primary_cell": report["primary_cell"],
        "saved_example": {"cell": report["primary_cell"], "audit": 0, "claim": "C22"},
        "validation": {"file": VALIDATION, "passed": validation["passed"], "sha256": sha256(os.path.join(PKG, VALIDATION))},
        "rerun": {"file": "results/rerun.public.json", "matched": load("results/rerun.public.json")["matched"]},
        "cells": cells,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    # The export checker ships with the site so a visitor can run it next to data.json.
    shutil.copyfile(os.path.join(SITE, "tools", "check_export.py"), os.path.join(SITE, "public", "check_export.py"))
    print("wrote", os.path.relpath(OUT, PKG), f"({os.path.getsize(OUT)} bytes, {len(cells)} settings)")


if __name__ == "__main__":
    main()
