#!/usr/bin/env bash
# Downloads the default quantized model into models/.
#
# We don't vendor the .gguf in git (see .gitignore) since it's ~2GB —
# too large for a repo and unnecessary to version. Run this once after
# cloning.
set -euo pipefail

MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/models"
MODEL_URL="https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"
MODEL_FILE="$MODEL_DIR/qwen2.5-3b-instruct-q4_k_m.gguf"

mkdir -p "$MODEL_DIR"

if [ -f "$MODEL_FILE" ]; then
    echo "Model already present at $MODEL_FILE — skipping download."
    exit 0
fi

echo "Downloading Qwen2.5-3B-Instruct (Q4_K_M, ~2GB) to $MODEL_FILE ..."
curl -L --fail -o "$MODEL_FILE" "$MODEL_URL"
echo "Done."
