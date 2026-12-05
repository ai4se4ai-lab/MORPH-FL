#!/usr/bin/env bash
# run e5-smoke__e5__20261204-195743 task 1: {"model": "deepseek7b", "seed": 1, "shard": 0}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e5 --subjects smoke --model deepseek7b --seed 1 --shard 0 --shards 25 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT --smoke 1
