# Technical Documentation — Harbor Coding Task Factory

## 1. Architecture Overview

```mermaid
flowchart LR
    R["pallets/click @ 8.5.1<br/>(cf19179e...)"] --> P["Stage 1: prepare<br/>Verify clean HEAD &<br/>collect pass_to_pass pool"]
    F["features.yaml<br/>(5-axis variation)"] --> S["Stage 2: spec<br/>LLM / cached spec<br/>instruction + edits + tests"]
    P --> S
    S --> B["Stage 3: build<br/>Throwaway worktree<br/>git diff -> Harbor v0.25.0"]
    B --> V["Stage 4: validate<br/>harbor lint + nop (0.0)<br/>+ oracle (1.0)"]
    V -- "fail (<=3 retries)" --> S
    V -- "pass" --> M["Stage 5: mutation<br/>2 deliberate mutations<br/>per task"]
    M --> REP["Stage 6: report<br/>validation/summary.md"]
```

## 2. Design Decisions & Assumptions
- **Target Repository (`pallets/click` @ `8.5.1`)**: Chosen over `zod` and `jsoncpp` for fast Python/pytest iteration and zero native build toolchain overhead. Verified clean at `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (`2350 passed, 108 skipped, 1 xfailed` in 6.63s).
- **Search-and-Replace Edits vs. Full-File Generation**: `src/click/core.py` is ~3,825 lines. Generating minimal search-and-replace edits keeps LLM prompts compact, avoids output truncation, and produces clean `git diff` patches.
- **Reward Calculation (`tests/evaluate.py`)**: Mirrors SWE-bench/Harbor rules:
  - Any `pass_to_pass` regression failure -> `0.0`
  - All `fail_to_pass` tests pass -> `1.0`
  - Partial pass -> `passed / total`
  - Always writes a float to `/logs/verifier/reward.txt` so Harbor never receives a `null` reward.
- **Line Endings**: All generated shell scripts (`solve.sh`, `test.sh`) and `Dockerfile` are written with Unix LF (`\n`) on Windows so Linux Docker containers execute them without `\r` errors.
- **Harbor `0.25.0` Schema Compliance**: Inspected `harbor/cli/template-task` and `harbor lint` directly (`docs/HARBOR_NOTES.md`): `schema_version = "1.4"`, `verifier.environment_mode = "separate"`, `tests/Dockerfile`, and pinned `flit_core==4.2.0` / `pytest==9.2.0` in `environment/Dockerfile`.

## 3. Task Variation Strategy (5 Substantively Different Axes)
Instead of rewording similar tasks, `features.yaml` enforces 5 distinct behavioral axes:
1. **`bytesize_param_type`** (*Parameter Type — Numeric/Unit Parsing*): `click.ByteSize` converts SI (`KB`..`PB`) and IEC (`KiB`..`PiB`) strings into `int` bytes.
2. **`duration_param_type`** (*Parameter Type — Temporal/Compound Parsing*): `click.Duration` parses compound tokens (`1h30m`, `1w2d`) into `datetime.timedelta`.
3. **`mutually_exclusive_option`** (*Cross-Option Conflict Validation*): `Option(..., mutually_exclusive=[...])` checks `ParameterSource.COMMANDLINE` across options after parsing.
4. **`requires_option`** (*Cross-Option Dependency Validation*): `Option(..., requires=[...])` enforces conditional presence of dependent parameters when triggered on the CLI.
5. **`command_aliases`** (*Command Routing & Help Rendering*): `Command(..., aliases=[...])` and `Group.add_command` extend command resolution, collision detection (`ValueError`), and `--help` formatting.

All 5 features were verified absent upstream via `git grep` (`validation/upstream_absence.md`).

## 4. Models & Tools Declared
- **Agent / Fallback Spec Author**: **Antigravity (Gemini 4 Hydrogen)** — used to engineer the pipeline, inspect Harbor `0.25.0` internals, author/verify cached specs in `pipeline/cache/*.json`, and run validation.
- **Role of `pipeline/cache/`**: Holds pre-generated JSON task specs (`instruction_md`, `edits`, `test_feature_py`, `mutations`) from earlier generation runs so `--skip-llm` can deterministically rebuild, lint, validate, and mutation-test all 5 Harbor packages without network/API calls.
- **Configured LLM SDK**: `anthropic==2.17.0` (`pipeline/stages.py`).
  - *Workaround logged*: In `anthropic==2.17.0`, `messages.create()` does not accept `temperature` as a top-level keyword argument, so `temperature` was removed from the API call.
  - *Workaround logged*: The host's `ANTHROPIC_BASE_URL` (`https://zenmux.ai/api/anthropic`) returned `402` (zero balance) on paid models (`anthropic/claude-sonnet-4.5`) and `529 OverloadedError` on free-tier models (`z-ai/glm-4.7-flash-free`, `z-ai/glm-4.6v-flash-free`). Therefore, specs were cached in `pipeline/cache/` and rebuilt deterministically via `--skip-llm`.
- **Other Tools**: Python `3.14.0`, `harbor==0.25.0`, `pytest==9.2.0`, `pyyaml==6.0.4`, `python-pptx==1.0.2`, `flit_core==4.2.0`, `git 2.52.0`.

## 5. Known Limitations & Manual Fixes
- **Docker / WSL2 Not Installed on Host**: `wsl --status` reported WSL is not installed and Docker Desktop is not installed (requires admin elevation + reboot). Consequently, `harbor lint` passed on all 5 tasks and `nop=0.0` / `oracle=1.0` + `2/2` mutation checks were verified in isolated local worktrees (`LOCAL_ONLY`), while live `harbor run` inside Docker containers remains pending Docker Desktop installation.
- **Manual Fixes**: None required on the generated task packages (`0` retries with `--skip-llm`).
