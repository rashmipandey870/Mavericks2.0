import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

from pipeline.stages import (
    stage_build,
    stage_mutation,
    stage_prepare,
    stage_spec,
    stage_validate,
)
from pipeline.utils import setup_logging


def write_summary(results: list[dict[str, Any]], out_path: Path) -> None:
    lines = [
        "# Validation Summary",
        "",
        "| Task ID | `nop` Reward | `oracle` Reward | Retries | Mutation Score | Execution Mode | Manual Fixes |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        mut = f"{r['mut_killed']}/{r['mut_total']}"
        lines.append(
            f"| `{r['id']}` | `{r['nop_reward']}` | `{r['oracle_reward']}` | "
            f"{r['retries']} | {mut} | {r['docker_status']} | {r['manual_fixes']} |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Harbor v0.25.x Coding Task Factory")
    parser.add_argument("--repo", default="repos/click", help="Path to local target repo")
    parser.add_argument("--out", default="tasks", help="Output directory for Harbor tasks")
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    parser.add_argument("--features", default="features.yaml", help="Path to features.yaml")
    parser.add_argument("--only", default=None, help="Run only this feature ID")
    parser.add_argument("--skip-llm", action="store_true", help="Rebuild from cached LLM specs")
    parser.add_argument("--dry-run", action="store_true", help="Print plan without executing")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    logger = setup_logging(root / "validation" / "pipeline.log")

    config = yaml.safe_load((root / args.config).read_text(encoding="utf-8"))
    features_doc = yaml.safe_load((root / args.features).read_text(encoding="utf-8"))
    features = features_doc["features"]
    if args.only:
        features = [f for f in features if f["id"] == args.only]
        if not features:
            logger.error(f"Feature ID '{args.only}' not found in {args.features}")
            return 1

    if args.dry_run:
        logger.info("DRY RUN: would process features: %s", [f["id"] for f in features])
        return 0

    repo_dir = (root / args.repo).resolve()
    out_dir = (root / args.out).resolve()
    val_dir = root / "validation"
    work_root = root / "tmp_worktrees"
    prompts_dir = root / "pipeline" / "prompts"
    cache_dir = root / "pipeline" / "cache"
    harbor_runs_dir = root / "harbor_runs"

    pass_to_pass = stage_prepare(repo_dir, config, val_dir, logger)

    max_retries = config["llm"].get("max_retries", 3)
    results: list[dict[str, Any]] = []

    for feat in features:
        fid = feat["id"]
        retry_feedback = ""
        retries_used = 0
        success = False
        for attempt in range(max_retries):
            try:
                spec = stage_spec(
                    feat,
                    repo_dir,
                    config,
                    prompts_dir,
                    cache_dir,
                    args.skip_llm,
                    retry_feedback,
                    logger,
                )
                task_dir, work_dir = stage_build(
                    feat, spec, repo_dir, work_root, out_dir, pass_to_pass, config, logger
                )
                val_res = stage_validate(
                    fid, task_dir, repo_dir, work_dir, val_dir, harbor_runs_dir, logger
                )
                mut_killed, mut_total = stage_mutation(
                    fid, spec, task_dir, work_dir, val_dir, logger
                )
                results.append(
                    {
                        "id": fid,
                        "nop_reward": val_res["nop_reward"],
                        "oracle_reward": val_res["oracle_reward"],
                        "retries": retries_used,
                        "mut_killed": mut_killed,
                        "mut_total": mut_total,
                        "docker_status": val_res["docker_status"],
                        "manual_fixes": "None",
                    }
                )
                success = True
                break
            except Exception as exc:
                retries_used += 1
                retry_feedback = str(exc)
                logger.error(f"[{fid}] Attempt {attempt + 1} failed: {exc}")
                (val_dir / fid).mkdir(parents=True, exist_ok=True)
                (val_dir / fid / f"retry_{attempt + 1}.log").write_text(
                    retry_feedback, encoding="utf-8"
                )

        if not success:
            logger.error(f"[{fid}] Failed after {max_retries} attempts")
            results.append(
                {
                    "id": fid,
                    "nop_reward": "FAIL",
                    "oracle_reward": "FAIL",
                    "retries": retries_used,
                    "mut_killed": 0,
                    "mut_total": 0,
                    "docker_status": "FAILED",
                    "manual_fixes": "Failed",
                }
            )

    if not args.only:
        write_summary(results, val_dir / "summary.md")
    logger.info("Pipeline finished.")
    return 0 if all(r["oracle_reward"] == 1.0 for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
