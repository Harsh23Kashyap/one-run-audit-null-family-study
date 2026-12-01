import json
import os
import shutil
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import run_extension  # noqa: E402
from famaudit import runio  # noqa: E402
from famaudit.analysis import primary_decision  # noqa: E402


def _fake_package(tmp_path, seal=True):
    for rel in run_extension.MUST_BE_SEALED:
        dst = tmp_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(os.path.join(PKG, rel), dst)
    (tmp_path / "results").mkdir(exist_ok=True)
    if seal:
        files = {rel: runio.sha256_file(str(tmp_path / rel)) for rel in run_extension.MUST_BE_SEALED}
        (tmp_path / "results" / "freeze.json").write_text(json.dumps({"label": "protocol", "files": files}))
    return tmp_path


def test_refuses_without_a_seal(tmp_path):
    pkg = _fake_package(tmp_path, seal=False)
    assert run_extension.main(["--pkg", str(pkg), "--out", "results/runs/x", "--check-only"]) == 3


def test_refuses_when_a_sealed_file_changed(tmp_path):
    pkg = _fake_package(tmp_path)
    with open(pkg / "PROTOCOL.md", "a") as f:
        f.write("\nedited after the seal\n")
    assert run_extension.main(["--pkg", str(pkg), "--out", "results/runs/x", "--check-only"]) == 3


def test_refuses_when_the_seal_misses_runner_code(tmp_path):
    pkg = _fake_package(tmp_path)
    rec = json.loads((pkg / "results" / "freeze.json").read_text())
    rec["files"].pop("src/famaudit/tail.py")
    (pkg / "results" / "freeze.json").write_text(json.dumps(rec))
    assert run_extension.main(["--pkg", str(pkg), "--out", "results/runs/x", "--check-only"]) == 3


def test_refuses_to_overwrite_results(tmp_path):
    pkg = _fake_package(tmp_path)
    (pkg / "results" / "runs" / "x").mkdir(parents=True)
    assert run_extension.main(["--pkg", str(pkg), "--out", "results/runs/x", "--check-only"]) == 4
    assert run_extension.main(["--pkg", str(pkg), "--out", "results/runs/y", "--check-only"]) == 0


def test_run_dir_and_receipts_are_write_once(tmp_path):
    d = runio.make_run_dir(str(tmp_path / "run"))
    with pytest.raises(FileExistsError):
        runio.make_run_dir(d)
    runio.write_receipt(os.path.join(d, "r.json.gz"), {"a": 1})
    with pytest.raises(FileExistsError):
        runio.write_receipt(os.path.join(d, "r.json.gz"), {"a": 2})


def _records(pairs):
    audits = [{"audit": i, "u": i} for i in range(len(pairs))]
    per_u = {str(i): {"gdp": {"exceeds": a}, "four_atom": {"exceeds": b}} for i, (a, b) in enumerate(pairs)}
    return audits, per_u


def test_decision_rules():
    audits, per_u = _records([(True, False)] * 870 + [(True, True)] * 10 + [(False, False)] * 120)
    assert primary_decision(audits, per_u, "gdp", "four_atom", 0.874)["decision"] == "supported"
    assert primary_decision(audits, per_u, "gdp", "four_atom", 0.5)["decision"].startswith("inconclusive")
    audits, per_u = _records([(True, True)] * 40 + [(True, False)] * 10 + [(False, False)] * 950)
    assert primary_decision(audits, per_u, "gdp", "four_atom")["decision"].startswith("tie")
    audits, per_u = _records([(True, False)] * 30 + [(False, False)] * 970)
    assert primary_decision(audits, per_u, "gdp", "four_atom")["decision"].startswith("refuted")
