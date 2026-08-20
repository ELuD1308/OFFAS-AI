#!/usr/bin/env bash
set -euo pipefail

MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/model"
MODEL_URL="https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"
MODEL_FILE="$MODEL_DIR/qwen2.5-3b-instruct-q4_k_m.gguf"

mkdir -p "$MODEL_DIR"

if [ -f "$MODEL_FILE" ]; then
    echo "Model already present at $MODEL_FILE — skipping download."
    exit 0
fi

echo "Downloading Qwen2.5-3B-Instruct Q4_K_M..."
curl -L --fail --retry 10 --retry-delay 5 --retry-all-errors \
    -o "$MODEL_FILE" "$MODEL_URL"

echo "Done."
