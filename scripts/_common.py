"""Small helpers shared by the analysis scripts."""
import sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

C.ensure_dirs()

V0 = "iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ"


def strip_diacritics(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))


def words():
    return C.WORDS.read_text(encoding="utf8").split("\n")[:300]


def load_dict(path):
    """word -> list of pronunciations (last tab-separated column)."""
    d = {}
    for line in open(path, encoding="utf8"):
        p = line.rstrip("\n").split("\t")
        d.setdefault(p[0], []).append(p[-1])
    return d


def frame_targets(path):
    """Target word interval and its phones for every 'I say ___ again' frame in an MFA TextGrid."""
    import textgrid
    tg = textgrid.TextGrid.fromFile(str(path))
    ws = [x for x in tg[0] if x.mark]
    P = tg[1]
    out = []
    for i, iv in enumerate(ws):
        if iv.mark == "say" and i + 2 < len(ws) and ws[i + 2].mark == "again":
            w = ws[i + 1]
            out.append((w, [p for p in P if p.mark and p.minTime >= w.minTime - 1e-6 and p.maxTime <= w.maxTime + 1e-6]))
    return out


def formant_object(snd):
    f = C.FORMANT
    return snd.to_formant_burg(f["time_step"], f["max_number_of_formants"], f["maximum_formant"],
                               f["window_length"], f["pre_emphasis_from"])
