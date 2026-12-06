#!/bin/bash
set -euo pipefail

echo "=== [1/5] Verifying clean baseline repo ==="
git -C repos/click rev-parse HEAD
git -C repos/click status --short

echo "=== [2/5] Running Automated Harbor Task Factory ==="
python -m pipeline.run --repo repos/click --out tasks/ --skip-llm

echo "=== [3/5] Inspecting Generated Harbor Package (bytesize_param_type) ==="
ls -la tasks/bytesize_param_type tasks/bytesize_param_type/solution tasks/bytesize_param_type/tests tasks/bytesize_param_type/environment

echo "=== [4/5] Showing nop (0.0), oracle (1.0), and mutation evidence ==="
tail -n 5 validation/bytesize_param_type/local_nop.log
tail -n 5 validation/bytesize_param_type/local_oracle.log
cat validation/bytesize_param_type/mutation.log

echo "=== [5/5] Consolidated Validation Summary ==="
cat validation/summary.md
