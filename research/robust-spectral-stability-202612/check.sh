#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export CUDA_VISIBLE_DEVICES="" WEIGHTS=0
for mode in normal optimised warnings; do
    flags=(-I -B)
    case "$mode" in
        optimised) flags=(-I -O -B) ;;
        warnings) flags=(-I -B -W error) ;;
    esac
    echo "Checking $mode"
    for script in empirical inference search curves grids; do
        python3 "${flags[@]}" "$script.py" --check
    done
    python3 "${flags[@]}" verify.py
    python3 "${flags[@]}" -m unittest discover -s . -p 'test_*.py'
done
python3 -I -B -W error test_gmp.py --sanitize
