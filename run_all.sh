#!/bin/sh
# Runs the finite checks. Exit status is non-zero if a check fails or the time limit is reached.
set -eu
cd "$(dirname "$0")"
mkdir -p logs
PY="${PYTHON:-python3}"
if "$PY" -I check_steps.py > logs/check_steps.log 2>&1; then
    cat logs/check_steps.log
else
    cat logs/check_steps.log
    echo "run_all.sh: FAILED"
    exit 1
fi
grep -q "ALL CHECKS PASSED" logs/check_steps.log
echo "run_all.sh: OK"
