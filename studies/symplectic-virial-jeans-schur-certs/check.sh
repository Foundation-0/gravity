#!/usr/bin/env bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 LEAN_NUM_THREADS=1
cd "$(dirname "$0")"
tmp=$(mktemp -d "$PWD/.check.XXXXXXXX")
trap 'rm -r -- "$tmp"' EXIT

# Build from the three source files so cached diagnostics cannot mask a failure.
mkdir "$tmp/lean"
cp lean/{lean-toolchain,lakefile.toml,SymplecticJeansCert.lean} "$tmp/lean/"
(
    cd "$tmp/lean"
    exec 9>/tmp/aletheia_lean_build.lock
    flock 9
    measure() {
        python3 -I -B - "$@" <<'PY'
import os
import re
import resource
import subprocess
import sys
from pathlib import Path

cmd = sys.argv[1:]
proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
if proc.returncode:
    sys.exit(proc.stdout or f"failed with status {proc.returncode}")
peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
print(f"{os.path.basename(cmd[0])} peak RSS {peak} KiB")
if peak >= 250 * 1024:
    sys.exit("RSS limit exceeded")
if cmd[0] == "lake":
    source = Path("SymplecticJeansCert.lean").read_text()
    names = re.findall(r"^theorem (\w+)", source, re.M)
    checked = re.findall(r"'Exact\.(\w+)' does not depend on any axioms", proc.stdout)
    if len(names) < 60 or sorted(checked) != sorted(names) or "depends on axioms:" in proc.stdout:
        sys.exit(proc.stdout + "\nincomplete dependency check")
    print(f"{len(names)} theorems with empty dependencies")
PY
    }
    measure lake build
    export LEAN_PATH="$PWD/.lake/build/lib/lean"
    measure "$HOME/.local/bin/leanchecker" --fresh SymplecticJeansCert
)

verifier=python/verify_symplectic_jeans.py
python3 -I -B "$verifier" >"$tmp/plain"
python3 -I -O -B "$verifier" >"$tmp/optimized"
python3 -I -B -W error "$verifier" >"$tmp/warnings"
flags=(-std=c11 -Wall -Wextra -Werror src/symplectic_jeans_cert.c)
"${CC:-cc}" "${flags[@]}" -O3 -o "$tmp/fast"
"${CC:-cc}" "${flags[@]}" -O1 -g -fsanitize=address,undefined \
    -fno-omit-frame-pointer -fno-sanitize-recover=all -no-pie -o "$tmp/sanitized"
"$tmp/fast" >"$tmp/c"
"$tmp/sanitized" >"$tmp/san"
for name in plain optimized warnings c san; do
    cmp certificate.json "$tmp/$name"
done
"$tmp/fast" --bench
sha256sum certificate.json
