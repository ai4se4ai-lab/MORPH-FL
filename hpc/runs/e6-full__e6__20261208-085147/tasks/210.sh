#!/usr/bin/env bash
# run e6-full__e6__20261208-085147 task 210: {"model": "deepseek7b", "seed": 2, "shard": 10}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e6 --subjects confirm250 --model deepseek7b --seed 2 --shard 10 --shards 50 --data $PO_DATA/confirm250 --models $PO_DATA/models --out $PO_OUT
