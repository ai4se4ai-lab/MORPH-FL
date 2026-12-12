#!/usr/bin/env bash
# run move__e5__20261206-164058 task 147: {"model": "deepseek7b", "seed": 3, "shard": 22}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e5 --subjects pilot50 --model deepseek7b --seed 3 --shard 22 --shards 25 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
