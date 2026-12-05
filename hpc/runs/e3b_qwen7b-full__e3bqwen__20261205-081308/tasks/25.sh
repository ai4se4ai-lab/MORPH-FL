#!/usr/bin/env bash
# run e3b_qwen7b-full__e3bqwen__20261205-081308 task 25: {"model": "qwen7b", "seed": 3, "shard": 5}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e3b --subjects pilot50 --model qwen7b --seed 3 --shard 5 --shards 10 --pad-chars 13448 --data $PO_DATA/pilot50 --models $PO_DATA/models --out $PO_OUT
