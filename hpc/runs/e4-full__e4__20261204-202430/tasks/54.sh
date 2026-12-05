#!/usr/bin/env bash
# run e4-full__e4__20261204-202430 task 54: {"model": "deepseek7b", "seed": 3, "shard": 4}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e4 --subjects pilot50 --model deepseek7b --seed 3 --shard 4 --shards 10 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
