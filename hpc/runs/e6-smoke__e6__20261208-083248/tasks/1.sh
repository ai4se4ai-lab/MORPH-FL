#!/usr/bin/env bash
# run e6-smoke__e6__20261208-083248 task 1: {"model": "deepseek7b", "seed": 1, "shard": 0}
set -euo pipefail
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

PYTHONPATH=$PO_CODE/src:$PO_CODE python -m experiments.revision.run --experiment e6 --subjects confirm250 --model deepseek7b --seed 1 --shard 0 --shards 50 --data $PO_DATA/confirm250 --models $PO_DATA/models --out $PO_OUT --smoke 1
