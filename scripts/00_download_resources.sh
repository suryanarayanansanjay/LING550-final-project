#!/usr/bin/env bash
# Stage 0. Download the third-party resources into resources/ (not redistributed here).
#   MFA english_mfa acoustic model v3.1.0 and the MFA English (US), English (India) and
#   US ARPAbet dictionaries, pinned to the mfa-models commit used for the paper;
#   Hillenbrand et al. (1995) vowel data (h95) from the phonTools R package (CRAN mirror).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p resources
MFA_COMMIT=9cbc4c96af41b8a0acbd98eb75888839af9f1e17
RAW=https://raw.githubusercontent.com/MontrealCorpusTools/mfa-models/$MFA_COMMIT/dictionary/english
get() { [ -s "resources/$2" ] && echo "have $2" || { echo "downloading $2"; curl -fL --retry 3 -o "resources/$2" "$1"; }; }
get https://github.com/MontrealCorpusTools/mfa-models/releases/download/acoustic-english_mfa-v3.1.0/english_mfa.zip english_mfa.zip
get $RAW/us_mfa/english_us_mfa.dict english_us_mfa.dict
get $RAW/india_mfa/english_india_mfa.dict english_india_mfa.dict
get $RAW/us_arpa/english_us_arpa.dict english_us_arpa.dict
get https://raw.githubusercontent.com/cran/phonTools/760ad82606113512c48a864fb0e86fd14c121cf8/data/h95.rda h95.rda
if command -v sha256sum >/dev/null; then sha256sum -c scripts/resources.sha256; else shasum -a 256 -c scripts/resources.sha256; fi
