#!/usr/bin/env bash
set -euo pipefail

# Reproducible certification replay for the magnetized Spitzer isothermal slab:
#   - Compiles zero-libm C99 interval certifier at -O0, -O2, UBSan (and ASan when virtual memory is unlimited)
#   - Verifies FMA=0, hwsqrt=0, x87=0 via objdump -d and zero libm via nm -u
#   - Verifies -O0 == -O2 == UBSan byte-identical output via SHA-256 (plus UBSan+ASan when ulimit -v is unlimited)
#   - Runs paired control + sabotage tests (--sabotage)
#   - Optionally runs SymPy identity and Gauss-Jacobi spectral checks

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CODE_DIR="$ROOT_DIR/code"
OUT_DIR="${1:-$ROOT_DIR/results}"
mkdir -p "$OUT_DIR"

CFLAGS_COMMON="-std=c99 -Wall -Wextra -Werror -ffp-contract=off -frounding-math -fno-fast-math -mno-fma -mno-80387 -fno-builtin"

BIN_O0="$OUT_DIR/spitzer_cert_O0"
BIN_O2="$OUT_DIR/spitzer_cert_O2"
BIN_SAN="$OUT_DIR/spitzer_cert_san"

gcc $CFLAGS_COMMON -O0 "$CODE_DIR/spitzer_cert.c" -o "$BIN_O0"
gcc $CFLAGS_COMMON -O2 "$CODE_DIR/spitzer_cert.c" -o "$BIN_O2"
gcc $CFLAGS_COMMON -O1 -fsanitize=undefined -fno-sanitize-recover=all -fno-omit-frame-pointer "$CODE_DIR/spitzer_cert.c" -o "$BIN_SAN"

# Machine-code audit: FMA=0, zero hardware sqrt, zero x87, zero external math functions
AUDIT_TXT="$OUT_DIR/audit_cert.txt"
{
  echo "=== Compiler ==="
  gcc --version | head -n 1
  echo "=== Disassembly FMA / hwsqrt / x87 check (-O0 and -O2) ==="
  for b in "$BIN_O0" "$BIN_O2"; do
    fma_cnt=$(objdump -d "$b" | awk 'BEGIN{c=0} {l=tolower($0)} l ~ /(^|[^a-z0-9_])v?fn?m(add|sub)/ {c++} END{print c+0}')
    sqr_cnt=$(objdump -d "$b" | awk 'BEGIN{c=0} {l=tolower($0)} l ~ /(^|[^a-z0-9_])v?sqrt[sp]d/ {c++} END{print c+0}')
    x87_cnt=$(objdump -d "$b" | awk 'BEGIN{c=0} {l=tolower($0)} l ~ /(^|[^a-z0-9_])f(ld|st|add|sub|mul|div|sqrt)/ {c++} END{print c+0}')
    echo "$(basename "$b"): FMA=$fma_cnt hwsqrt=$sqr_cnt x87=$x87_cnt"
    test "$fma_cnt" -eq 0
    test "$sqr_cnt" -eq 0
    test "$x87_cnt" -eq 0
  done
  echo "=== Undefined symbols (zero libm) ==="
  nm -u "$BIN_O2"
  if nm -u "$BIN_O2" | grep -Eq '\b(sqrt|pow|exp|log|sin|cos|tan|fesetround|fegetround)\b'; then
    echo "ERROR: unexpected libm symbol"
    exit 1
  fi
} > "$AUDIT_TXT"

OUT_O0="$OUT_DIR/cert_O0.txt"
OUT_O2="$OUT_DIR/cert_O2.txt"
OUT_SAN="$OUT_DIR/cert_san.txt"

"$BIN_O0" --sabotage > "$OUT_O0"
"$BIN_O2" --sabotage > "$OUT_O2"
"$BIN_SAN" --sabotage > "$OUT_SAN"

SHA_O0=$(sha256sum "$OUT_O0" | awk '{print $1}')
SHA_O2=$(sha256sum "$OUT_O2" | awk '{print $1}')
SHA_SAN=$(sha256sum "$OUT_SAN" | awk '{print $1}')

if [ "$SHA_O0" != "$SHA_O2" ] || [ "$SHA_O0" != "$SHA_SAN" ]; then
  echo "ERROR: output mismatch across -O0 ($SHA_O0), -O2 ($SHA_O2), UBSan ($SHA_SAN)" >&2
  exit 1
fi

VMEM_LIMIT=$(ulimit -v 2>/dev/null || echo unlimited)
SHA_ASAN="skipped_vmem_${VMEM_LIMIT}"
if [ "$VMEM_LIMIT" = "unlimited" ]; then
  BIN_ASAN="$OUT_DIR/spitzer_cert_asan"
  OUT_ASAN="$OUT_DIR/cert_asan.txt"
  gcc $CFLAGS_COMMON -O1 -fsanitize=undefined,address -fno-omit-frame-pointer "$CODE_DIR/spitzer_cert.c" -o "$BIN_ASAN"
  "$BIN_ASAN" --sabotage > "$OUT_ASAN"
  SHA_ASAN=$(sha256sum "$OUT_ASAN" | awk '{print $1}')
  rm -f "$BIN_ASAN" "$OUT_ASAN"
  if [ "$SHA_O0" != "$SHA_ASAN" ]; then
    echo "ERROR: output mismatch under UBSan+ASan ($SHA_ASAN vs $SHA_O0)" >&2
    exit 1
  fi
fi

{
  echo "=== Payload SHA256 ==="
  echo "Parity: -O0 == -O2 == UBSan"
  echo "SHA256(-O0)=$SHA_O0"
  echo "SHA256(-O2)=$SHA_O2"
  echo "SHA256(UBSan)=$SHA_SAN"
  echo "SHA256(UBSan+ASan)=$SHA_ASAN"
} >> "$AUDIT_TXT"

{
  echo "FMA=0"
  echo "hwsqrt=0"
  echo "x87=0"
  echo "-O0 == -O2 == UBSan"
  echo "Compiler=$(gcc --version | head -n 1)"
  echo "SHA256(-O0)=$SHA_O0"
  echo "SHA256(-O2)=$SHA_O2"
  echo "SHA256(UBSan)=$SHA_SAN"
  cat "$OUT_O2"
} > "$OUT_DIR/results_spitzer_cert.txt"

rm -f "$BIN_O0" "$BIN_O2" "$BIN_SAN" "$OUT_O0" "$OUT_O2" "$OUT_SAN"

if [ "${RUN_PYTHON:-0}" = "1" ]; then
  PY="${PYTHON_BIN:-python3}"
  "$PY" -B "$CODE_DIR/derive_spitzer_identities.py" > "$OUT_DIR/.tmp_derive_spitzer_identities.txt"
  mv -f "$OUT_DIR/.tmp_derive_spitzer_identities.txt" "$OUT_DIR/derive_spitzer_identities.txt"
  "$PY" -B "$CODE_DIR/verify_spitzer_spectral.py" > "$OUT_DIR/.tmp_verify_spitzer_spectral.txt"
  mv -f "$OUT_DIR/.tmp_verify_spitzer_spectral.txt" "$OUT_DIR/verify_spitzer_spectral.txt"
fi

echo "REPLAY_OK sha256=$SHA_O2"
