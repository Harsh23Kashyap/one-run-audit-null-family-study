# Public redactions: study-002

Six files that name a folder on the study laptop are kept out of the public release. Four of them are published as copies that differ only in the path prefix; the two receipts are not published.

| Kept private | Public copy | Original sha256 |
|---|---|---|
| `PROTOCOL.md` (sealed) | `PROTOCOL.public.md` | 48642beb519bef8ca5b5a313fc2865d95251c72ea0c02ea2bda6969dc8fb6728 (also in `results/freeze.json`) |
| `results/rerun.json` (first output) | `results/rerun.public.json` | 414cda7aafdc908da9801758b2319b32ede6755ed74f29bab15632b058a97b88 |
| `results/runs/rerun-1.meta.json` (first output) | `results/runs/rerun-1.meta.public.json` | 030c1efcc3e173f1b3a92c8bb5d298ea6eda6e3fd7bd1a9d576897d8f715166b |
| `qa/export-check.log` (QA output) | `qa/export-check.public.log` | ac0a6667581e53012addd7dbf1f155a89d9e7061095637f525ddd030b8970a3b |
| `results/runs/eval-1.receipt.json.gz` (run receipt) | none | da421fd277fda215190b201f70124fa3acead2c556e5e6cd94c84f6d0e312a09 |
| `results/baseline/run-1.receipt.json.gz` (baseline receipt) | none | c5050f50a01e4edacd64ee48158ea5347ae20385b29704560f020324f9aeeff9 |

Each public copy replaces the local path prefix with `<research-root>` or `<home>` and changes nothing else. Because `PROTOCOL.md` itself is not public, `check-seal` runs only on the private handoff; the per-setting records and their gzip receipts in `results/runs/eval-1/` are public unchanged.

## Private context (added in the audit stage)

Two more files referred to private working records and are published only as copies without those lines. A third was edited in place.

| Kept private | Public copy | Original sha256 |
|---|---|---|
| `SELECTION.md` | `SELECTION.public.md` | 86082215c8d27cabad13bd3c530635b596e249e8fe1ed3b1fd3755b66d74b569 |
| `SOURCES.md` | `SOURCES.public.md` | c2a671ae7b5c9b04dc2773d4b445f9df4de8e1e21cbf14d226267a711ddc7685 |
| `website/UI-SPEC.md` (edited in place: the two reader lines were made generic) | none | becafe20b08b8cab8bff25f7e7cb68f0fcb74cd1afffc6428f36ace2efdcf296 (before the edit) |

`SELECTION.public.md` changes seven sentences and no score, gate result or paper fact. `SOURCES.public.md` drops the section listing local working records and shortens one "used for" cell.

