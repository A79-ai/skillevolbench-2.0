#!/usr/bin/env bash
# Builds SkillEvolBench 2.0: clones the original SkillEvolBench at the commit
# these corrections were made against, then applies the corrected tests.
# Usage: scripts/apply.sh [destination folder]
set -euo pipefail
DEST="${1:-SkillEvolBench-2.0}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
git clone https://github.com/AIoT-MLSys-Lab/SkillEvolBench.git "$DEST"
cd "$DEST"
git checkout -q 9e3daa3
git apply "$HERE/patches/skillevolbench-2.0.patch"
echo "SkillEvolBench 2.0 is ready in $DEST"
