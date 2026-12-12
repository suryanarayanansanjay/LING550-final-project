#!/usr/bin/env bash
# Run the whole pipeline from the recording to the results.
#   ./run_all.sh            all stages (needs the `mfa` command for stage 4)
#   ./run_all.sh --from 5   skip download and alignment, reuse build/ from an earlier run
# Python stages use `python` (override with PYTHON=...). Stage 4 uses `mfa` on PATH, or set
# MFA_RUN to a prefix such as "conda run -n mfa".
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python}
FROM=0; [ "${1:-}" = "--from" ] && FROM=$2
step() { n=$1; shift; if [ "$n" -ge "$FROM" ]; then echo; echo "== stage $n: $*"; "$@"; fi; }
step 0  bash scripts/00_download_resources.sh
step 1  $PY scripts/01_segment.py
step 3  $PY scripts/03_prepare_mfa.py
step 4  ${MFA_RUN:-} bash scripts/04_align.sh
step 5  $PY scripts/05_measure_vowels.py
step 6  $PY scripts/06_measure_vot.py
step 7  $PY scripts/07_rhoticity.py
step 8  $PY scripts/08_narrow_transcription.py
step 9  $PY scripts/09_vowel_analysis.py
step 10 $PY scripts/10_write_textgrid.py
step 11 $PY scripts/11_transcription_patterns.py
step 12 $PY scripts/12_inde_template_distance.py
step 13 $PY scripts/13_inde_feature_agreement.py
step 14 $PY scripts/14_length_contrasts.py
step 15 $PY scripts/15_onset_r_type.py
step 16 $PY scripts/16_retroflex_F3.py
step 17 $PY scripts/17_figures.py
step 18 $PY scripts/18_build_workbook.py
step 19 $PY scripts/19_check_results.py
