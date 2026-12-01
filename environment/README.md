# Environment for study-002

Python 3.13 with numpy 2.5.5, scipy 1.18.1 and pytest 9.2.0, pinned in `uv.lock`.

On a fresh machine with uv installed:

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`uv sync --frozen` installs exactly the locked versions into `environment/.venv` and fails rather than re-resolving. Without network access it needs the same wheels in a local uv cache (`UV_CACHE_DIR=<cache> uv sync --offline --frozen`). If uv is not available, `python3.13 -m venv .venv && .venv/bin/pip install numpy==2.5.5 scipy==1.18.1 pytest==9.2.0` gives the same top-level versions without the hash pins.

Runs use no credentials and no network. The commands in PROTOCOL.md wrap them in `sandbox-exec` with network denied and `env -i`.
