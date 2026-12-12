#!/usr/bin/env bash
# run move2__e7__20261207-014522 task 74: {"model": "deepseek7b", "seed": 1, "shard": 24}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e7 --subjects pilot50 --model deepseek7b --seed 1 --shard 24 --shards 25 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
