#!/usr/bin/env bash
# 使い方: ./run.sh
#
# 3業界のデータが隣のベンチリポに置かれている前提で走る。
# 置き場所が違う場合は cross.py に --doboku / --kikai / --bim で渡す。
set -euo pipefail
cd "$(dirname "$0")"
exec python3 cross.py "$@"
