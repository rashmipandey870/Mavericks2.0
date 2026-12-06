import json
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
    out = res.stdout + "\n" + res.stderr
    logs.append(out)
    for line in res.stdout.splitlines():
        if " PASSED" in line:
            passed += 1
    return passed, len(node_ids), "\n".join(logs)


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

    reward_path.write_text(f"{reward}\n", encoding="utf-8")
    print(f"REWARD={reward}")


if __name__ == "__main__":
    main()
