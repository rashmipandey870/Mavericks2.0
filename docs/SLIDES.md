# Innodata AI Hackathon — Idea & Prototype Submission Slides

## Slide 1: Title
- **Title**: Automated Harbor v0.25.x Coding Task Factory
- **Subtitle**: Track 1 — `pallets/click` (`8.5.1`) Feature-Development Benchmark Generator
- **Metadata**: Innodata AI Hackathon | December 2026

## Slide 2: Problem & Objective
- Hand-crafting benchmark tasks is slow, error-prone, and fails under standardized Docker grading.
- **Goal**: Build an automated, repeatable **Task Factory Pipeline** that reads an unmodified repo (`pallets/click` @ `cf19179e...`) and outputs 5 validated Harbor `0.25.0` feature-development task packages.

## Slide 3: Pipeline Architecture
- **6-Stage Automated Pipeline** (`python -m pipeline.run`):
  1. `prepare`: Verify clean `HEAD` & collect 80-test `pass_to_pass` regression pool.
  2. `spec`: Generate `instruction.md`, search-and-replace edits, `test_feature.py`, and mutations.
  3. `build`: Apply edits in throwaway worktree, export `git diff`, assemble Harbor `1.4` package.
  4. `validate`: Run `harbor lint`, `nop` (`0.0`), and `oracle` (`1.0`) with up to 3 auto-retries.
  5. `mutation`: Apply 2 deliberate mutations per task and verify test suite catches both.
  6. `report`: Emit `validation/summary.md`.

## Slide 4: 5-Axis Task Variation Strategy
- `bytesize_param_type` — `click.ByteSize` (SI/IEC numeric unit parsing)
- `duration_param_type` — `click.Duration` (compound temporal string -> `timedelta`)
- `mutually_exclusive_option` — `@click.option(..., mutually_exclusive=[...])` (cross-option conflict)
- `requires_option` — `@click.option(..., requires=[...])` (cross-option dependency)
- `command_aliases` — `@group.command(aliases=[...])` (subcommand routing & `--help` rendering)
- *All 5 confirmed absent upstream via `git grep` (`validation/upstream_absence.md`).*

## Slide 5: Validation & Mutation Results
| Task ID | `nop` | `oracle` | `harbor lint` | Mutation Score |
|---|---|---|---|---|
| `bytesize_param_type` | `0.0` | `1.0` | PASS | `2/2` (100%) |
| `duration_param_type` | `0.0` | `1.0` | PASS | `2/2` (100%) |
| `mutually_exclusive_option` | `0.0` | `1.0` | PASS | `2/2` (100%) |
| `requires_option` | `0.0` | `1.0` | PASS | `2/2` (100%) |
| `command_aliases` | `0.0` | `1.0` | PASS | `2/2` (100%) |

## Slide 6: Models, Tools & Limitations
- **Tools**: Python 3.14, Harbor `0.25.0`, `pytest 9.2.0`, `anthropic 2.17.0`, `python-pptx 1.0.2`, `git 2.52.0`.
- **Models Declared**: Antigravity (Gemini 4 Hydrogen) for pipeline engineering & cached spec synthesis; `anthropic` SDK configured for live LLM runs.
- **Limitations**: Host lacks WSL2/Docker Desktop (requires admin + reboot), so `nop`/`oracle` were verified in isolated local worktrees + `harbor lint`; Docker container run is ready via `harbor run`.

## Slide 7: Links & Next Steps
- **GitHub Repository**: https://github.com/rashmipandey870/Mavericks2.0 (tag: `submission-v1`)
- **Walkthrough Demo**: `<INSERT_DEMO_VIDEO_URL>` (`demo/SCRIPT.md` + `demo/run_demo.sh`)
