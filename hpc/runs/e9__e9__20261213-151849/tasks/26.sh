#!/usr/bin/env bash
# run e9__e9__20261213-151849 task 26: {"model": "deepseek7b", "seed": 3, "shard": 1}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e9 --subjects confirm250 --model deepseek7b --seed 3 --shard 1 --shards 5 --data $PO_DATA/confirm250 --models $PO_DATA/models --out $PO_OUT
