#!/bin/bash
set -uo pipefail
cd /app
python /tests/evaluate.py
