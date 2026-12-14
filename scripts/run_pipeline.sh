#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export SPARK_LOCAL_IP=127.0.0.1
mode=${1:-sample}
[[ "$mode" == sample || "$mode" == raw ]] || { echo 'Gunakan sample atau raw'; exit 2; }
python -m src.run_pipeline "$mode"
