"""Paths and analysis settings shared by every script in scripts/."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Inputs kept in the repository
WAV = ROOT / "data" / "recording" / "SuryanarayananSanjay.flac"   # lossless FLAC of the original 16-bit WAV
WORDS = ROOT / "data" / "wordlist" / "words.txt"
INDE_ADDITIONS = ROOT / "data" / "dictionaries" / "inde_additions.dict"
CORRECTIONS = ROOT / "data" / "corrections"
FONTS = ROOT / "fonts"

# Third-party resources fetched by scripts/00_download_resources.sh (not committed)
RES = ROOT / "resources"
MFA_MODEL = RES / "english_mfa.zip"
DICT_US = RES / "english_us_mfa.dict"
DICT_INDIA = RES / "english_india_mfa.dict"
DICT_ARPA = RES / "english_us_arpa.dict"
H95 = RES / "h95.rda"

# Intermediate files (regenerated, not committed)
BUILD = ROOT / "build"
SEGMENTS = BUILD / "segments.json"
MAPPING = BUILD / "mapping.json"
MFA_IN = BUILD / "mfa_in"
DICT_COMBINED = BUILD / "combined.dict"
DICT_US_ONLY = BUILD / "us_only.dict"
DICT_INDIA_ONLY = BUILD / "india_only.dict"
ALIGN_COMBINED = BUILD / "mfa_out" / "full.TextGrid"
ALIGN_GA = BUILD / "mfa_out_us" / "full.TextGrid"
ALIGN_INDE = BUILD / "mfa_out_india" / "full.TextGrid"
MEASUREMENTS = BUILD / "measurements.csv"
VOT = BUILD / "vot.csv"
NARROW = BUILD / "narrow.json"

# Outputs (committed so the results can be read without running anything)
RESULTS = ROOT / "results"
TABLES = RESULTS / "tables"
FIGURES = RESULTS / "figures"
TEXTGRID_OUT = RESULTS / "SuryanarayananSanjay_aligned.TextGrid"
WORKBOOK_OUT = RESULTS / "SuryanarayananSanjay_FP_data.xlsx"

# Analysis settings (see the paper, Section II)
FORMANT = dict(time_step=0.005, max_number_of_formants=5, maximum_formant=5000,
               window_length=0.025, pre_emphasis_from=50)
MIN_VOWEL_MS = 40          # shorter vowels are excluded from vowel summaries
ASPIRATION_VOT_MS = 30     # VOT at or above this counts as aspirated
GLIDE_THRESHOLD_HZ = 423   # FACE/GOAT glide below this is transcribed [eː oː]
TAP_DIP_DB = 5             # onset /r/ tap: intensity dip of at least 5 dB ...
TAP_MAX_MS = 45            # ... lasting no more than 45 ms


def ensure_dirs():
    for p in (BUILD, TABLES, FIGURES):
        p.mkdir(parents=True, exist_ok=True)
