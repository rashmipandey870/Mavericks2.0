# Walkthrough Demo Script (~4 Minutes)

## 0:00 – 0:30 | Problem & Approach
- Show `README.md` and `features.yaml`.
- Explain Track 1 goal: an automated **Harbor v0.25.x Task Factory** targeting `pallets/click` at release `8.5.1` (`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`), generating 5 substantively different feature tasks.

## 0:30 – 1:30 | Pipeline Execution
- Run `demo/run_demo.sh` (executes `python -m pipeline.run --repo repos/click --out tasks/ --skip-llm`).
- Point out the 6 stages in real-time logs: `prepare` -> `spec` -> `build` -> `validate` -> `mutation` -> `report`.

## 1:30 – 2:30 | Generated Harbor Task Tour (`tasks/bytesize_param_type/`)
- List `tasks/bytesize_param_type/` showing all 5 required Harbor components:
  - `instruction.md`
  - `task.toml` (`schema_version = "1.4"`, full 40-char `base_commit`)
  - `environment/Dockerfile`
  - `solution/solve.sh` & `solution/patch.diff`
  - `tests/test.sh`, `tests/evaluate.py`, `tests/fail_to_pass.json`, `tests/pass_to_pass.json`

## 2:30 – 3:30 | Validation (`nop=0.0`, `oracle=1.0`) & Mutation Testing
- Show `harbor lint` pass output and `local_nop.log` (`REWARD=0.0`) vs `local_oracle.log` (`REWARD=1.0`).
- Show `validation/bytesize_param_type/mutation.log` (`2/2` killed).

## 3:30 – 4:00 | Summary Report & Takeaways
- Display `validation/summary.md` showing all 5 tasks with `nop=0.0`, `oracle=1.0`, `0` retries, `2/2` mutation score, and `0` manual fixes.
