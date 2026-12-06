# Harbor v0.25.0 Schema & Execution Notes

Verified directly from the installed `harbor==0.25.0` package in `.venv/Lib/site-packages/harbor/`.

## Task Directory Layout
Each task lives under `tasks/<task_id>/`:
```
tasks/<task_id>/
├── instruction.md          # Complete requirement spec (only file visible to the evaluated agent)
├── task.toml               # Task metadata and runtime timeouts (schema_version = "1.4")
├── environment/
│   └── Dockerfile          # Base image (python:3.12-slim), copies/clones repo at base_commit, installs click + pytest
├── solution/
│   ├── solve.sh            # Executed by `harbor run -a oracle`; applies patch.diff inside /app
│   └── patch.diff          # Reference git diff against base_commit
└── tests/
    ├── test.sh             # Executed by Harbor verifier from /app; writes reward to /logs/verifier/reward.txt
    ├── test_feature.py     # New feature tests (fail_to_pass)
    ├── fail_to_pass.json   # List of new feature pytest node IDs
    ├── pass_to_pass.json   # List of baseline regression pytest node IDs
    └── evaluate.py         # Runs pytest on fail_to_pass + pass_to_pass and computes SWE-bench reward
```

## `task.toml` Schema (`schema_version = "1.4"`)
Verified from `harbor/cli/template-task/task.toml` and `harbor/models/task/config.py` (`TaskConfig`):
```toml
schema_version = "1.4"

[metadata]
repo = "https://github.com/pallets/click"
base_commit = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
license = "BSD-3-Clause"
task_id = "<task_id>"

[verifier]
timeout_sec = 900.0

[agent]
timeout_sec = 900.0

[environment]
build_timeout_sec = 600.0
```

## Oracle & Verifier Execution (`harbor/agents/oracle.py` & `template-task/tests/test.sh`)
- **`nop` agent**: Leaves `/app` untouched. Runs `/tests/test.sh`. Expected reward in `/logs/verifier/reward.txt`: `0.0`.
- **`oracle` agent**: Uploads `solution/` to container `/solution`, runs `chmod +x /solution/solve.sh` and executes `/solution/solve.sh` (logging stdout to `/logs/agent/oracle.txt`). Then Harbor runs `/tests/test.sh`. Expected reward in `/logs/verifier/reward.txt`: `1.0`.
- **Reward calculation**:
  - If any `pass_to_pass` regression test fails: `0.0`
  - Else if all `fail_to_pass` feature tests pass: `1.0`
  - Else: `passed_fail_to_pass / total_fail_to_pass` (float in `[0.0, 1.0)`)
  - Always writes a valid float string to `/logs/verifier/reward.txt` so Harbor never sees a `null` reward.
