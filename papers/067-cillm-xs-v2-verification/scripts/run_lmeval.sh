#!/bin/bash
export PYTHONPATH=$HOME/workspace/goals/goal/hidden_files/audit-067/pylibs
export OMP_NUM_THREADS=4
export HF_DATASETS_OFFLINE=0
PY=$HOME/workspace/goals/goal/hidden_files/audit-066/venv/bin/python
MODEL=$HOME/workspace/goals/goal/hidden_files/audit-067/model
for task in arc_easy arc_challenge piqa hellaswag; do
  echo "=== $task start $(date -Is) ==="
  $PY -m lm_eval --model hf --model_args pretrained=$MODEL,trust_remote_code=True,dtype=float32 --tasks $task --num_fewshot 0 --batch_size 64 --output_path logs/lmeval-$task --log_samples 2>&1 | tail -25
  echo "=== $task end $(date -Is) ==="
done
