#!/usr/bin/env bash
# Sets up the alpha conda environment with timesfm 2.x on Apple Silicon (arm64).
#
# timesfm 1.0.0 on PyPI is the old JAX-only version (requires paxml, jaxlib==0.4.26,
# etc. — none of which work on arm64). We install 2.x from GitHub source instead.
#
# Prerequisites: brew install git-lfs && git lfs install
#
# Usage: bash scripts/setup_env.sh

set -euo pipefail

if ! command -v git-lfs &>/dev/null; then
    echo "ERROR: git-lfs is required. Install with: brew install git-lfs && git lfs install"
    exit 1
fi

echo "==> Creating conda environment from environment.yml..."
conda env create -f environment.yml

echo "==> Installing torch and safetensors (timesfm 2.x runtime deps)..."
conda run -n alpha pip install "torch>=2.3" safetensors

echo "==> Installing timesfm 2.x from GitHub source (--no-deps to skip old PyPI constraints)..."
conda run -n alpha pip install \
    "timesfm[torch] @ git+https://github.com/google-research/timesfm.git" \
    --no-deps

echo ""
echo "Done. Activate with:"
echo "  conda activate alpha"
echo ""
echo "Smoke test:"
echo "  python -c \"from timesfm.timesfm_2p5.timesfm_2p5_torch import TimesFM_2p5_200M_torch; print('timesfm 2.x OK')\""
