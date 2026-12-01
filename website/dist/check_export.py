"""Check an audit record exported from the study site.

    python3 check_export.py <record.json> [--data data.json] [--run results/runs/eval-1]
    python3 check_export.py --self-test [--data data.json]

The record is checked against data.json: the data file's own sha256, the package version, the claim ids,
the audit's stored error count u, each family's stored eps reading and exceedance flag, and the setting's
exceedance counts recounted from all of its audits. With --run, the same fields are also checked against the
raw run record the site was built from. Exit 0 when every check passes, 1 otherwise.
"""
import argparse
import copy
import hashlib
import json
import os
import sys

FAMILIES = ("gdp", "four_atom", "laplace")


def canonical_sha256(data):
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def default_data_path():
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (os.path.join(here, "data.json"), os.path.join(here, "..", "dist", "data.json")):
        if os.path.exists(candidate):
            return candidate
    return os.path.join(here, "data.json")


def check(record, data, run_dir=None):
    problems = []
    need = ("schema", "package_version", "data_sha256", "claim_ids", "case", "readings", "setting_counts", "source")
    missing = [k for k in need if k not in record]
    if missing:
        return [f"record lacks {', '.join(missing)}"]
    if record["schema"] != 1:
        problems.append(f"schema {record['schema']} is not 1")
    if canonical_sha256(data) != data.get("data_sha256"):
        problems.append("data.json does not match its own data_sha256 (edited after the build)")
    if record["data_sha256"] != data.get("data_sha256"):
        problems.append("record data_sha256 differs from data.json")
    if record["package_version"] != data.get("package_version"):
        problems.append("record package_version differs from data.json")
    claim_ids = {c["id"] for c in data["claims"]}
    if not record["claim_ids"]:
        problems.append("record names no claim ids")
    problems += [f"claim id {c} is not in data.json" for c in record["claim_ids"] if c not in claim_ids]

    case = record["case"]
    cells = {c["id"]: c for c in data["cells"]}
    cell = cells.get(case.get("cell"))
    if cell is None:
        return problems + [f"setting {case.get('cell')} is not in data.json"]
    audit = case.get("audit")
    if not isinstance(audit, int) or isinstance(audit, bool) or not 0 <= audit < len(cell["u"]):
        return problems + [f"audit index {audit} is outside 0 to {len(cell['u']) - 1}"]
    u = cell["u"][audit]
    if case.get("u") != u:
        problems.append(f"u is {case.get('u')}, the stored error count of audit {audit} is {u}")
    for key in ("n", "r", "delta", "rule", "mechanism", "params", "true_eps"):
        if case.get(key) != cell[key]:
            problems.append(f"case {key} {case.get(key)!r} differs from data.json {cell[key]!r}")

    stored = cell["per_u"][str(u)]
    for fam in FAMILIES:
        got = record["readings"].get(fam, {})
        eps, exceeds, status = stored[fam]
        if got.get("eps") != eps:
            problems.append(f"{fam} eps {got.get('eps')!r} differs from the stored {eps!r}")
        if got.get("exceeds") is not exceeds:
            problems.append(f"{fam} exceeds flag {got.get('exceeds')!r} differs from the stored {exceeds!r}")
        if got.get("status") != status:
            problems.append(f"{fam} status {got.get('status')!r} differs from the stored {status!r}")
        if isinstance(got.get("eps"), (int, float)) and got.get("exceeds") is not (got["eps"] > cell["true_eps"]):
            problems.append(f"{fam} exceeds flag does not equal eps > true eps")
    if record["readings"].get("steinke", {}).get("eps") != stored["steinke"]:
        problems.append("Steinke et al. eps differs from the stored value")

    counts = record["setting_counts"]
    if counts.get("n_audits") != len(cell["u"]):
        problems.append(f"n_audits {counts.get('n_audits')} is not {len(cell['u'])}")
    for fam in FAMILIES:
        recount = sum(1 for v in cell["u"] if cell["per_u"][str(v)][fam][1])
        if counts.get(fam) != recount or recount != cell["families"][fam]["exceed_count"]:
            problems.append(f"{fam} count {counts.get(fam)} differs from the recount {recount} or the stored {cell['families'][fam]['exceed_count']}")

    compare = record.get("compare", {})
    for side in ("above", "below"):
        if compare and compare.get(side) not in FAMILIES:
            problems.append(f"compare {side} {compare.get(side)!r} is not a family")

    source = record["source"]
    if source.get("record") != cell["source"] or source.get("record_sha256") != cell["source_sha256"]:
        problems.append("source record or its sha256 differs from data.json")

    if run_dir:
        path = os.path.join(run_dir, f"{cell['id']}.json")
        with open(path, "rb") as f:
            raw_bytes = f.read()
        if hashlib.sha256(raw_bytes).hexdigest() != cell["source_sha256"]:
            problems.append(f"{path} sha256 differs from the one data.json was built from")
        raw = json.loads(raw_bytes)
        if raw["audits"][audit]["u"] != case.get("u"):
            problems.append(f"run record has u {raw['audits'][audit]['u']} for audit {audit}")
        raw_u = raw["per_u"].get(str(case.get("u")), {})
        for fam in FAMILIES:
            got = record["readings"].get(fam, {})
            if raw_u.get(fam, {}).get("eps") != got.get("eps") or raw_u.get(fam, {}).get("exceeds") is not got.get("exceeds"):
                problems.append(f"run record differs for {fam}")
    return problems


def build_record(data, cell_id, audit):
    cell = {c["id"]: c for c in data["cells"]}[cell_id]
    u = cell["u"][audit]
    stored = cell["per_u"][str(u)]
    return {
        "schema": 1, "package_version": data["package_version"], "data_sha256": data["data_sha256"], "claim_ids": ["C1", "C2", "C22"],
        "case": {"cell": cell_id, "audit": audit, "u": u, **{k: cell[k] for k in ("n", "r", "delta", "rule", "mechanism", "params", "true_eps")}},
        "readings": {**{f: {"eps": stored[f][0], "exceeds": stored[f][1], "status": stored[f][2]} for f in FAMILIES}, "steinke": {"eps": stored["steinke"]}},
        "setting_counts": {"n_audits": len(cell["u"]), **{f: cell["families"][f]["exceed_count"] for f in FAMILIES}},
        "compare": {"above": "gdp", "below": "four_atom"},
        "source": {"record": cell["source"], "record_sha256": cell["source_sha256"]},
    }


def self_test(data):
    good = build_record(data, data["saved_example"]["cell"], data["saved_example"]["audit"])
    results = [("unchanged record is accepted", not check(good, data))]
    plants = {
        "error count u + 1": lambda r: r["case"].__setitem__("u", r["case"]["u"] + 1),
        "audit index moved": lambda r: r["case"].__setitem__("audit", r["case"]["audit"] + 1),
        "GDP exceedance flag flipped": lambda r: r["readings"]["gdp"].__setitem__("exceeds", not r["readings"]["gdp"]["exceeds"]),
        "family-free eps changed": lambda r: r["readings"]["four_atom"].__setitem__("eps", r["readings"]["four_atom"]["eps"] + 1e-9),
        "setting count changed": lambda r: r["setting_counts"].__setitem__("gdp", r["setting_counts"]["gdp"] - 1),
        "data sha256 changed": lambda r: r.__setitem__("data_sha256", "0" * 64),
        "unknown claim id": lambda r: r["claim_ids"].append("C99"),
    }
    for name, plant in plants.items():
        bad = copy.deepcopy(good)
        plant(bad)
        results.append((f"rejects: {name}", bool(check(bad, data))))
    for name, ok in results:
        print("ok  " if ok else "FAIL", name)
    return all(ok for _, ok in results)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("record", nargs="?")
    ap.add_argument("--data", default=None, help="data.json from the site (default: next to this script)")
    ap.add_argument("--run", default=None, help="optional raw run directory, for example results/runs/eval-1")
    ap.add_argument("--self-test", action="store_true", help="check that planted changes to a record are rejected")
    args = ap.parse_args()
    with open(args.data or default_data_path()) as f:
        data = json.load(f)
    if args.self_test:
        ok = self_test(data)
        print("self-test", "PASS" if ok else "FAIL")
        sys.exit(0 if ok else 1)
    if not args.record:
        ap.error("give a record file or --self-test")
    with open(args.record) as f:
        record = json.load(f)
    problems = check(record, data, args.run)
    for p in problems:
        print("FAIL", p)
    where = f"{record['case']['cell']} audit {record['case']['audit']}" if not problems else "record"
    print("export check", "FAIL" if problems else "PASS", f"({where})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
