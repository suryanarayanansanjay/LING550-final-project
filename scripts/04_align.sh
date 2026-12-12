#!/usr/bin/env bash
# Stage 4. Forced alignment with Montreal Forced Aligner 3.4.3 (english_mfa acoustic model),
# three runs: combined GA + IndE dictionary (used for measurement), GA only, IndE only.
set -euo pipefail
cd "$(dirname "$0")/.."
B=build; R=resources
OPTS="--clean -j 2 --beam 100 --retry_beam 400 --output_format long_textgrid"
mfa align $B/mfa_in $B/combined.dict   $R/english_mfa.zip $B/mfa_out       $OPTS
mfa align $B/mfa_in $B/us_only.dict    $R/english_mfa.zip $B/mfa_out_us    $OPTS
mfa align $B/mfa_in $B/india_only.dict $R/english_mfa.zip $B/mfa_out_india $OPTS
