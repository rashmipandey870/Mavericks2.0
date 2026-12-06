# Innodata AI Hackathon — Track 1: Automated Harbor Coding Task Factory

An automated, repeatable **Coding Task Factory** targeting `pallets/click` (tag `8.5.1`, commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`) that generates, packages, lints, validates (`nop=0.0`, `oracle=1.0`), and mutation-tests **5 substantively different feature-development tasks** in **Harbor v0.25.x** format.

## Prerequisites
- **Python 3.10+** (verified on Python 3.14.0)
- **Git**
- **Docker Desktop / Docker Engine** (required for full `harbor run` container execution; when Docker is unavailable on the host, the pipeline runs `harbor lint` + isolated worktree `nop`/`oracle` + mutation checks and logs `LOCAL_ONLY`)
- Optional for live LLM generation: `ANTHROPIC_API_KEY` (or run `--skip-llm` to rebuild deterministically from `pipeline/cache/`)

## Quick Start (One-Command Run)

```bash
# 1. Create and activate virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS / WSL2:
# source .venv/bin/activate

# 2. Install pinned dependencies
pip install -r requirements.txt

# 3. Clone unmodified target repository at verified baseline commit
git clone --depth 50 https://github.com/pallets/click repos/click
git -C repos/click checkout 8.5.1
pip install --no-deps --no-build-isolation -e repos/click

# 4. Run the Task Factory pipeline (rebuilds all 5 Harbor packages + validates + mutation tests)
python -m pipeline.run --repo repos/click --out tasks/ --skip-llm
```

To run with live LLM spec generation (requires funded `ANTHROPIC_API_KEY`):
```bash
python -m pipeline.run --repo repos/click --out tasks/
```

To run a single task:
```bash
python -m pipeline.run --repo repos/click --out tasks/ --only bytesize_param_type --skip-llm
```

## Expected Output
- `tasks/<task_id>/`: 5 Harbor v0.25.0 packages (`instruction.md`, `task.toml`, `environment/Dockerfile`, `solution/patch.diff` + `solve.sh`, `tests/test.sh` + `evaluate.py` + `test_feature.py` + `fail_to_pass.json` + `pass_to_pass.json`).
- `validation/summary.md`: Consolidated table with `nop=0.0`, `oracle=1.0`, retries, mutation scores (`2/2` per task), and execution mode.

## Running Inside Docker (Judges' Standardized Environment)
Once Docker is running:
```bash
harbor run -p tasks/bytesize_param_type -a nop -k 1 -o harbor_runs/bytesize_param_type/nop --no-delete -y
harbor run -p tasks/bytesize_param_type -a oracle -k 1 -o harbor_runs/bytesize_param_type/oracle --no-delete -y
```

## Troubleshooting
- **`pytest` fails on `test__expand_args.py` when run from repo root**: Always run `click` tests with `cwd=repos/click` (handled automatically by the pipeline).
- **Docker daemon not running on Windows**: Install/enable WSL2 + Docker Desktop, wait until `docker ps` succeeds, then re-run `python -m pipeline.run --repo repos/click --out tasks/ --skip-llm`.
- **LLM API 402/529**: Use `--skip-llm` to build and validate deterministically from `pipeline/cache/`.
