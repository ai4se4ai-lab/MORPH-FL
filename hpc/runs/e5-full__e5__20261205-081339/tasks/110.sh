#!/usr/bin/env bash
# run e5-full__e5__20261205-081339 task 110: {"model": "deepseek7b", "seed": 2, "shard": 10}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e5 --subjects pilot50 --model deepseek7b --seed 2 --shard 10 --shards 25 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
