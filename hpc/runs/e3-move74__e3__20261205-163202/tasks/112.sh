#!/usr/bin/env bash
# run e3-move74__e3__20261205-163202 task 112: {"model": "deepseek7b", "seed": 2, "shard": 12}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e3 --subjects pilot50 --model deepseek7b --seed 2 --shard 12 --shards 25 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
