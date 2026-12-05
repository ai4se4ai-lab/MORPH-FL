#!/usr/bin/env bash
# run e3b_deepseek7b-full__e3bdeep__20261205-081602 task 19: {"model": "deepseek7b", "seed": 2, "shard": 9}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e3b --subjects pilot50 --model deepseek7b --seed 2 --shard 9 --shards 10 --pad-chars 2832 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
