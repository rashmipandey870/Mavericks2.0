import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

import anthropic

from pipeline.utils import (
    copy_clean_repo,
    docker_available,
    extract_json_payload,
    run_cmd,
    write_lf,
)

EVALUATE_PY_TEMPLATE = '''import json
import os
import subprocess
import sys
from pathlib import Path


def run_pytest(node_ids: list[str], cwd: Path) -> tuple[int, int, str]:
    if not node_ids:
        return 0, 0, ""
    passed = 0
    logs = []
    # Run in a single pytest invocation with -v to parse per-test status
    cmd = [sys.executable, "-m", "pytest", "-v", "--tb=short", *node_ids]
    res = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, errors="replace")
    out = res.stdout + "\\n" + res.stderr
    logs.append(out)
    for line in res.stdout.splitlines():
        if " PASSED" in line:
            passed += 1
    return passed, len(node_ids), "\\n".join(logs)


def main() -> None:
    tests_dir = Path(__file__).resolve().parent
    app_dir = Path(os.environ.get("APP_DIR", "/app"))
    reward_path = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))
    reward_path.parent.mkdir(parents=True, exist_ok=True)

    fail_to_pass = json.loads((tests_dir / "fail_to_pass.json").read_text(encoding="utf-8"))
    pass_to_pass = json.loads((tests_dir / "pass_to_pass.json").read_text(encoding="utf-8"))

    # Copy test_feature.py into app_dir/tests/ temporarily if needed or run directly
    test_file = tests_dir / "test_feature.py"
    f2p_targets = [f"{test_file}::{nid.split('::', 1)[-1]}" for nid in fail_to_pass]

    f2p_passed, f2p_total, f2p_log = run_pytest(f2p_targets, app_dir)
    p2p_passed, p2p_total, p2p_log = run_pytest(pass_to_pass, app_dir)

    print("=== FAIL_TO_PASS ===")
    print(f2p_log)
    print(f"Summary: {f2p_passed}/{f2p_total} passed")
    print("=== PASS_TO_PASS ===")
    print(f"Summary: {p2p_passed}/{p2p_total} passed")
    if p2p_passed < p2p_total:
        print(p2p_log)

    if p2p_passed < p2p_total:
        reward = 0.0
    elif f2p_total > 0 and f2p_passed == f2p_total:
        reward = 1.0
    elif f2p_total > 0:
        reward = round(f2p_passed / f2p_total, 4)
    else:
        reward = 0.0

    reward_path.write_text(f"{reward}\\n", encoding="utf-8")
    print(f"REWARD={reward}")


if __name__ == "__main__":
    main()
'''


def stage_prepare(
    repo_dir: Path, config: dict[str, Any], validation_dir: Path, logger: Any
) -> list[str]:
    logger.info("=== Stage 1: prepare ===")
    status = run_cmd(["git", "status", "--porcelain"], cwd=repo_dir)
    if status.returncode != 0 or status.stdout.strip():
        raise RuntimeError(f"Repository {repo_dir} is not clean:\n{status.stdout}")

    head = run_cmd(["git", "rev-parse", "HEAD"], cwd=repo_dir).stdout.strip()
    expected = config["repo"]["base_commit"]
    if head != expected:
        raise RuntimeError(f"HEAD {head} != expected base_commit {expected}")
    logger.info(f"Verified clean repo at {head}")

    pool_path = validation_dir / "pass_to_pass_pool.json"
    if pool_path.exists():
        pool = json.loads(pool_path.read_text(encoding="utf-8"))
        logger.info(f"Loaded cached pass_to_pass pool ({len(pool)} tests)")
        return pool

    reg_files = config["validation"]["regression_test_files"]
    cmd = [sys.executable, "-m", "pytest", "-v", "--tb=no", *reg_files]
    res = run_cmd(cmd, cwd=repo_dir, timeout=120)
    if res.returncode != 0:
        raise RuntimeError(f"Baseline regression suite failed:\n{res.stdout}\n{res.stderr}")

    passing_ids: list[str] = []
    for line in res.stdout.splitlines():
        if " PASSED" in line:
            node_id = line.split(" PASSED")[0].strip()
            if node_id:
                passing_ids.append(node_id)

    # Cap at 80 fast deterministic tests so Harbor trials stay snappy
    selected = passing_ids[:80]
    pool_path.parent.mkdir(parents=True, exist_ok=True)
    pool_path.write_text(json.dumps(selected, indent=2), encoding="utf-8")
    logger.info(f"Collected {len(selected)} passing regression tests into {pool_path}")
    return selected


def _extract_code_context(repo_dir: Path, target_files: list[str], feature_id: str) -> str:
    chunks: list[str] = []
    for rel in target_files:
        p = repo_dir / rel
        if not p.exists():
            continue
        lines = p.read_text(encoding="utf-8").splitlines()
        if len(lines) <= 1200:
            content = "\n".join(f"{i+1}: {l}" for i, l in enumerate(lines))
            chunks.append(f"--- {rel} (full, {len(lines)} lines) ---\n{content}")
        else:
            # Extract key slices around relevant classes for core.py
            slices = [(0, 120)]
            if "option" in feature_id or "mutually" in feature_id or "requires" in feature_id:
                for idx, line in enumerate(lines):
                    if line.startswith("class Option(") or "def handle_parse_result(" in line:
                        slices.append((max(0, idx - 5), min(len(lines), idx + 180)))
            if "alias" in feature_id or "command" in feature_id:
                for idx, line in enumerate(lines):
                    if line.startswith("class Command(") or line.startswith("class Group("):
                        slices.append((max(0, idx - 5), min(len(lines), idx + 200)))
            if "decorat" in rel or "core.py" in rel:
                for idx, line in enumerate(lines):
                    if "def add_command(" in line or "def get_command(" in line or "def format_commands(" in line:
                        slices.append((max(0, idx - 5), min(len(lines), idx + 90)))
            # Merge/deduplicate line ranges
            shown: set[int] = set()
            excerpt_lines: list[str] = []
            for start, end in slices:
                for i in range(start, end):
                    if i not in shown:
                        shown.add(i)
                        excerpt_lines.append(f"{i+1}: {lines[i]}")
            chunks.append(f"--- {rel} (relevant excerpts of {len(lines)} lines) ---\n" + "\n".join(excerpt_lines))
    return "\n\n".join(chunks)


def stage_spec(
    feature: dict[str, Any],
    repo_dir: Path,
    config: dict[str, Any],
    prompts_dir: Path,
    cache_dir: Path,
    skip_llm: bool,
    retry_feedback: str,
    logger: Any,
) -> dict[str, Any]:
    fid = feature["id"]
    cache_file = cache_dir / f"{fid}.json"
    if skip_llm and cache_file.exists() and not retry_feedback:
        logger.info(f"[{fid}] Using cached LLM spec from {cache_file}")
        return json.loads(cache_file.read_text(encoding="utf-8"))

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        if cache_file.exists():
            logger.warning(f"[{fid}] ANTHROPIC_API_KEY missing; falling back to cache")
            return json.loads(cache_file.read_text(encoding="utf-8"))
        raise RuntimeError("ANTHROPIC_API_KEY is not set and no cached spec exists.")

    prompt_tpl = (prompts_dir / "generate_task.txt").read_text(encoding="utf-8")
    code_context = _extract_code_context(repo_dir, feature.get("target_files", []), fid)
    ac_text = "\n".join(f"- {c}" for c in feature["acceptance_criteria"])
    fb_text = f"PREVIOUS ATTEMPT FAILED. FIX THESE ERRORS:\n{retry_feedback}" if retry_feedback else ""

    prompt = prompt_tpl.format(
        feature_id=fid,
        title=feature["title"],
        description=feature["description"],
        acceptance_criteria=ac_text,
        code_context=code_context,
        retry_feedback=fb_text,
    )

    logger.info(f"[{fid}] Calling {config['llm']['model']}...")
    client = anthropic.Anthropic(api_key=api_key)
    msg = client.messages.create(
        model=config["llm"]["model"],
        max_tokens=config["llm"]["max_tokens"],
        messages=[{"role": "user", "content": prompt}],
    )
    raw = msg.content[0].text
    payload = extract_json_payload(raw)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def _apply_edits(work_dir: Path, edits: list[dict[str, str]]) -> None:
    for edit in edits:
        target = work_dir / edit["file"]
        if not target.exists():
            raise FileNotFoundError(f"Edit target not found: {edit['file']}")
        content = target.read_text(encoding="utf-8")
        find_str = edit["find"]
        if find_str not in content:
            raise ValueError(f"Could not find target snippet in {edit['file']}:\n{find_str[:200]}")
        target.write_text(content.replace(find_str, edit["replace"], 1), encoding="utf-8")


def stage_build(
    feature: dict[str, Any],
    spec: dict[str, Any],
    repo_dir: Path,
    work_root: Path,
    out_dir: Path,
    pass_to_pass: list[str],
    config: dict[str, Any],
    logger: Any,
) -> tuple[Path, Path]:
    fid = feature["id"]
    task_dir = out_dir / fid
    work_dir = work_root / fid
    copy_clean_repo(repo_dir, work_dir)

    _apply_edits(work_dir, spec["edits"])

    # Generate git diff patch
    diff_res = run_cmd(["git", "diff"], cwd=work_dir)
    if diff_res.returncode != 0 or not diff_res.stdout.strip():
        raise RuntimeError(f"[{fid}] git diff produced empty patch")

    # Assemble Harbor package directories
    (task_dir / "solution").mkdir(parents=True, exist_ok=True)
    (task_dir / "tests").mkdir(parents=True, exist_ok=True)
    (task_dir / "environment").mkdir(parents=True, exist_ok=True)

    write_lf(task_dir / "instruction.md", spec["instruction_md"].rstrip() + "\n")
    write_lf(task_dir / "solution" / "patch.diff", diff_res.stdout)
    write_lf(
        task_dir / "solution" / "solve.sh",
        "#!/bin/bash\nset -euo pipefail\ncd /app\ngit apply /solution/patch.diff\n",
    )

    test_feature_path = task_dir / "tests" / "test_feature.py"
    write_lf(test_feature_path, spec["test_feature_py"].rstrip() + "\n")

    # Collect fail_to_pass node IDs
    collect_res = run_cmd(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", str(test_feature_path)],
        cwd=work_dir,
        env={"PYTHONPATH": str(work_dir / "src")},
    )
    if collect_res.returncode != 0:
        raise RuntimeError(f"[{fid}] pytest collect failed:\n{collect_res.stdout}\n{collect_res.stderr}")

    f2p_ids = [
        f"test_feature.py::{line.split('::', 1)[1].strip()}"
        for line in collect_res.stdout.splitlines()
        if "::" in line and not line.startswith("=")
    ]
    if not f2p_ids:
        raise RuntimeError(f"[{fid}] No tests collected from test_feature.py")

    write_lf(task_dir / "tests" / "fail_to_pass.json", json.dumps(f2p_ids, indent=2) + "\n")
    write_lf(task_dir / "tests" / "pass_to_pass.json", json.dumps(pass_to_pass, indent=2) + "\n")
    write_lf(task_dir / "tests" / "evaluate.py", EVALUATE_PY_TEMPLATE)
    write_lf(
        task_dir / "tests" / "test.sh",
        "#!/bin/bash\nset -uo pipefail\ncd /app\npython /tests/evaluate.py\n",
    )

    base_commit = config["repo"]["base_commit"]
    tag = config["repo"]["release_tag"]
    repo_url = config["repo"]["url"]
    base_image = config["docker"]["base_image"]

    dockerfile = f"""FROM {base_image}

RUN apt-get update && apt-get install -y --no-install-recommends git \\
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN git clone --depth 1 --branch {tag} {repo_url} /app \\
    && git checkout {base_commit} \\
    && pip install --no-cache-dir flit_core==4.2.0 pytest==9.2.0 \\
    && pip install --no-cache-dir --no-build-isolation -e .
"""
    write_lf(task_dir / "environment" / "Dockerfile", dockerfile)
    write_lf(
        task_dir / "tests" / "Dockerfile",
        f"FROM {base_image}\nWORKDIR /app\n",
    )

    task_toml = f"""schema_version = "1.4"

[metadata]
task_id = "{fid}"
repo = "{repo_url}"
base_commit = "{base_commit}"
license = "{config['repo']['license']}"
category = "{feature['category']}"

[verifier]
timeout_sec = {config['docker']['verifier_timeout_sec']}
environment_mode = "separate"

[agent]
timeout_sec = {config['docker']['agent_timeout_sec']}

[environment]
build_timeout_sec = {config['docker']['build_timeout_sec']}
"""
    write_lf(task_dir / "task.toml", task_toml)
    logger.info(f"[{fid}] Built Harbor task package at {task_dir} ({len(f2p_ids)} fail_to_pass tests)")
    return task_dir, work_dir


def stage_validate(
    fid: str,
    task_dir: Path,
    repo_dir: Path,
    work_dir: Path,
    val_dir: Path,
    harbor_runs_dir: Path,
    logger: Any,
) -> dict[str, Any]:
    task_val_dir = val_dir / fid
    task_val_dir.mkdir(parents=True, exist_ok=True)

    # 1. Harbor lint check
    harbor_exe = str(Path(sys.executable).parent / "harbor")
    lint_res = run_cmd([harbor_exe, "lint", str(task_dir)])
    (task_val_dir / "harbor_lint.log").write_text(
        lint_res.stdout + "\n" + lint_res.stderr, encoding="utf-8"
    )
    if lint_res.returncode != 0:
        raise RuntimeError(f"[{fid}] harbor lint failed:\n{lint_res.stdout}\n{lint_res.stderr}")

    # 2. Local pre-flight verification (unmodified repo => 0.0, patched worktree => 1.0)
    eval_script = task_dir / "tests" / "evaluate.py"
    nop_reward_file = task_val_dir / "local_nop_reward.txt"
    nop_res = run_cmd(
        [sys.executable, str(eval_script)],
        cwd=repo_dir,
        env={
            "APP_DIR": str(repo_dir),
            "REWARD_PATH": str(nop_reward_file),
            "PYTHONPATH": str(repo_dir / "src"),
        },
    )
    (task_val_dir / "local_nop.log").write_text(nop_res.stdout + "\n" + nop_res.stderr, encoding="utf-8")
    nop_reward = float(nop_reward_file.read_text(encoding="utf-8").strip())
    if nop_reward != 0.0:
        raise RuntimeError(f"[{fid}] Expected local nop reward 0.0, got {nop_reward}\n{nop_res.stdout}")

    oracle_reward_file = task_val_dir / "local_oracle_reward.txt"
    oracle_res = run_cmd(
        [sys.executable, str(eval_script)],
        cwd=work_dir,
        env={
            "APP_DIR": str(work_dir),
            "REWARD_PATH": str(oracle_reward_file),
            "PYTHONPATH": str(work_dir / "src"),
        },
    )
    (task_val_dir / "local_oracle.log").write_text(
        oracle_res.stdout + "\n" + oracle_res.stderr, encoding="utf-8"
    )
    oracle_reward = float(oracle_reward_file.read_text(encoding="utf-8").strip())
    if oracle_reward != 1.0:
        raise RuntimeError(
            f"[{fid}] Expected local oracle reward 1.0, got {oracle_reward}\n{oracle_res.stdout}"
        )

    # 3. Docker Harbor run if daemon is available
    docker_status = "LOCAL_ONLY (Docker daemon not running on host)"
    if docker_available():
        for agent, expected in [("nop", 0.0), ("oracle", 1.0)]:
            out_path = harbor_runs_dir / fid / agent
            h_res = run_cmd(
                [
                    harbor_exe,
                    "run",
                    "-p",
                    str(task_dir),
                    "-a",
                    agent,
                    "-k",
                    "1",
                    "-o",
                    str(out_path),
                    "--no-delete",
                    "-y",
                ],
                timeout=600,
            )
            (task_val_dir / f"harbor_{agent}.log").write_text(
                h_res.stdout + "\n" + h_res.stderr, encoding="utf-8"
            )
            if h_res.returncode != 0:
                raise RuntimeError(f"[{fid}] harbor run -a {agent} failed:\n{h_res.stdout}\n{h_res.stderr}")
        docker_status = "DOCKER_VERIFIED"
    else:
        logger.warning(f"[{fid}] Docker not running; local worktree nop=0.0, oracle=1.0, harbor lint=PASS")

    return {
        "nop_reward": nop_reward,
        "oracle_reward": oracle_reward,
        "docker_status": docker_status,
    }


def stage_mutation(
    fid: str,
    spec: dict[str, Any],
    task_dir: Path,
    work_dir: Path,
    val_dir: Path,
    logger: Any,
) -> tuple[int, int]:
    mutations = spec.get("mutations", [])
    killed = 0
    logs: list[str] = []
    test_file = task_dir / "tests" / "test_feature.py"

    for idx, mut in enumerate(mutations, start=1):
        mut_dir = work_dir.parent / f"{fid}_mut_{idx}"
        copy_clean_repo(work_dir, mut_dir)
        target = mut_dir / mut["file"]
        text = target.read_text(encoding="utf-8")
        if mut["find"] not in text:
            logs.append(f"Mutation {idx} ({mut['name']}): SKIPPED (target snippet not found)")
            continue
        target.write_text(text.replace(mut["find"], mut["replace"], 1), encoding="utf-8")
        res = run_cmd(
            [sys.executable, "-m", "pytest", "-q", str(test_file)],
            cwd=mut_dir,
            env={"PYTHONPATH": str(mut_dir / "src")},
        )
        shutil.rmtree(mut_dir, ignore_errors=True)
        is_killed = res.returncode != 0
        if is_killed:
            killed += 1
        logs.append(
            f"Mutation {idx} ({mut['name']}): {'KILLED' if is_killed else 'SURVIVED'} (rc={res.returncode})"
        )

    (val_dir / fid / "mutation.log").write_text("\n".join(logs) + "\n", encoding="utf-8")
    logger.info(f"[{fid}] Mutation score: {killed}/{len(mutations)}")
    return killed, len(mutations)
