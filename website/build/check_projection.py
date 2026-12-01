"""Compare every field in dist/data.json and every claim sentence in dist/index.html back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import html
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = os.path.join(PKG, "website")
DIST = os.path.join(SITE, "dist")
FAMILIES = ("gdp", "four_atom", "laplace")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path):
    with open(path) as f:
        return json.load(f)


def check_cell(cell, report_cells, validated, problems):
    rel = cell["source"]
    if rel not in validated:
        problems.append(f"{cell['id']}: {rel} is not a validated input")
        return
    path = os.path.join(PKG, rel)
    if sha256(path) != cell["source_sha256"] or sha256(path) != validated[rel]:
        problems.append(f"{cell['id']}: source sha256 differs")
    raw = load(path)
    s, spec, rep = raw["summary"], raw["summary"]["cell"], report_cells[cell["id"]]
    for key in ("id", "mechanism", "params", "n", "r", "delta", "rule"):
        if cell[key] != spec[key]:
            problems.append(f"{cell['id']}: {key} differs")
    for key in ("true_eps", "n_audits", "base_seed", "cell_index"):
        if cell[key] != s[key]:
            problems.append(f"{cell['id']}: {key} differs")
    if cell["u"] != [a["u"] for a in sorted(raw["audits"], key=lambda a: a["audit"])]:
        problems.append(f"{cell['id']}: u values differ")
    if set(cell["per_u"]) != set(raw["per_u"]):
        problems.append(f"{cell['id']}: per_u keys differ")
    for u, entry in raw["per_u"].items():
        got = cell["per_u"].get(u, {})
        for fam in FAMILIES:
            if got.get(fam) != [entry[fam]["eps"], entry[fam]["exceeds"], entry[fam]["status"]]:
                problems.append(f"{cell['id']}: per_u {u} {fam} differs")
        if got.get("steinke") != entry["steinke"]["eps"]:
            problems.append(f"{cell['id']}: per_u {u} steinke differs")
    for fam in FAMILIES:
        f, sf, rf = cell["families"][fam], s["families"][fam], rep["families"][fam]
        expect = {"exceed_count": sf["exceed_count"], "critical_u": sf.get("critical_u"), "predicted_exceedance": sf.get("predicted_exceedance"),
                  "predicted_99_counts": rf.get("predicted_99_counts"), "mean_over_true": rf["mean_over_true"]}
        if f != expect:
            problems.append(f"{cell['id']}: {fam} summary differs")
    if cell["mcnemar_gdp_vs_four_atom"] != rep["mcnemar_gdp_vs_four_atom"]:
        problems.append(f"{cell['id']}: McNemar differs")


def main():
    problems = []
    data = load(os.path.join(DIST, "data.json"))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    claims = {c["id"]: c for c in load(os.path.join(PKG, "claims.json"))["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or their order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")

    validation = load(os.path.join(PKG, data["validation"]["file"]))
    if validation["passed"] is not True or data["validation"]["passed"] is not True:
        problems.append("validation did not pass")
    if sha256(os.path.join(PKG, data["validation"]["file"])) != data["validation"]["sha256"]:
        problems.append("validation file sha256 differs")
    if load(os.path.join(PKG, data["rerun"]["file"]))["matched"] is not data["rerun"]["matched"]:
        problems.append("rerun flag differs")
    report = load(os.path.join(PKG, data["run"] + ".report.json"))
    report_cells = {c["id"]: c for c in report["cells"]}
    if sorted(report_cells) != sorted(c["id"] for c in data["cells"]):
        problems.append("settings differ from the run report")
    if data["primary_cell"] != report["primary_cell"]:
        problems.append("primary setting differs")
    for cell in data["cells"]:
        check_cell(cell, report_cells, validation["inputs"], problems)

    if sha256(os.path.join(DIST, "check_export.py")) != sha256(os.path.join(SITE, "tools", "check_export.py")):
        problems.append("dist/check_export.py differs from tools/check_export.py")

    with open(os.path.join(DIST, "index.html"), encoding="utf-8") as f:
        page = f.read()
    # Claim paragraphs may wrap exponents in <span class="nb">; compare their text with tags removed.
    shown = [(cid, re.sub(r"<[^>]+>", "", inner)) for cid, inner in re.findall(r'data-claim="(C\d+)"[^>]*>(.*?)</p>', page, re.S)]
    if not shown:
        problems.append("index.html shows no claim sentences")
    ids = [cid for cid, _ in shown]
    missing = [cid for cid in claims if cid not in ids]
    twice = sorted({cid for cid in ids if ids.count(cid) > 1})
    if missing:
        problems.append(f"index.html does not show {', '.join(missing)}")
    if twice:
        problems.append(f"index.html shows {', '.join(twice)} more than once")
    for cid, text in shown:
        if cid not in claims:
            problems.append(f"index.html shows unknown claim {cid}")
        elif html.unescape(text).strip() != claims[cid]["text"]:
            problems.append(f"index.html text for {cid} differs from claims.json")

    for p in problems:
        print("FAIL", p)
    print(f"projection check: {len(data['cells'])} settings, {len(shown)} claim sentences on the page,", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
