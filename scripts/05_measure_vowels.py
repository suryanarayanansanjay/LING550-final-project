"""Stage 5. Target-word phones from the combined alignment, lexical set of the stressed
vowel, and F1-F3 at 20/50/80% of the stressed vowel -> build/measurements.csv."""
import csv, json
from collections import defaultdict
import numpy as np, parselmouth, textgrid
from _common import C, words, load_dict, formant_object

W = words()
US = load_dict(C.DICT_US); IN = load_dict(C.DICT_INDIA); ARPA = load_dict(C.DICT_ARPA)
VOW = set("i iː ɪ e eː ɛ ɛː æ a aː ɑ ɑː ɒ ɒː ɔ ɔː o oː ʊ u uː ʉ ʉː ə ɐ ʌ ɚ ɝ ɜ ɜː ej aj aw ow oj ɔj əw ɛə ɪə ʊə ɐ̃ ɪ̃ ə̃ ɛ̃ ã ĩ ũ iə ɚ ɝː".split())
def isv(ph): return ph in VOW or (len(ph) > 0 and ph[0] in "iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ")
ARPAV = {"IY": "FLEECE", "IH": "KIT", "EY": "FACE", "EH": "DRESS", "AE": "TRAP", "AA": "LOT/PALM", "AO": "THOUGHT",
         "OW": "GOAT", "UH": "FOOT", "UW": "GOOSE", "AH": "STRUT", "ER": "NURSE", "AY": "PRICE", "AW": "MOUTH", "OY": "CHOICE"}
THOUGHT = {"flaw", "thought", "salt", "sauce", "withdraw", "dawn", "broadcast", "water", "lawyer", "cloth"}
PALM = {"palm", "garage", "genre"}
BATH = {"bath", "laugh", "ask", "aunt", "answer", "contrast", "photograph"}

tg = textgrid.TextGrid.fromFile(str(C.ALIGN_COMBINED)); wt, pt = tg[0], tg[1]
mp = json.load(open(C.MAPPING))
snd = parselmouth.Sound(str(C.WAV)); fm = formant_object(snd); pitch = snd.to_pitch(0.01, 75, 400)
toks = []; ws = [x for x in wt if x.mark]
for i, iv in enumerate(ws):
    if iv.mark == "say" and i + 2 < len(ws) and ws[i + 2].mark == "again": toks.append(ws[i + 1])
seq = [(w, u["retake"]) for u in mp["utts"] for w in u["words"]]
assert len(seq) == len(toks), (len(seq), len(toks))
seen = defaultdict(int); rows = []
for (wi, ret), iv in zip(seq, toks):
    word = W[wi - 1]; assert iv.mark == word, (iv.mark, word)
    seen[word] += 1
    phs = [p for p in pt if p.minTime >= iv.minTime - 1e-4 and p.maxTime <= iv.maxTime + 1e-4 and p.mark]
    chosen = " ".join(p.mark for p in phs)
    inus = chosen in US[word]; inin = chosen in IN.get(word, [])
    match = "both" if inus and inin else "GA dict" if inus else "IndE dict" if inin else "neither"
    arpa = ARPA[word][0].split() if word in ARPA else []
    av = [a for a in arpa if a[-1].isdigit()]
    k = [j for j, a in enumerate(av) if a.endswith("1")]
    vph = [p for p in phs if isv(p.mark)]
    note = ""
    if k and len(vph) == len(av): v = vph[k[0]]; lab = av[k[0]][:-1]
    else:
        v = max(vph, key=lambda p: p.maxTime - p.minTime) if vph else None; lab = av[k[0]][:-1] if k else ""
        note = "stressed vowel picked by duration (vowel count mismatch)"
        if v is not None and v.mark == "ə":
            j = phs.index(v)
            if j > 0 and isv(phs[j - 1].mark): v = phs[j - 1]; note = "nucleus = vowel before centring offglide"
    lex = ARPAV.get(lab, "")
    if word in BATH: lex = "BATH"
    if word in THOUGHT: lex = "THOUGHT"
    if word in PALM: lex = "PALM"
    if lex == "LOT/PALM": lex = "LOT"
    nxt = arpa[arpa.index(av[k[0]]) + 1:arpa.index(av[k[0]]) + 2] if k else []
    if lab == "AA" and "R" in nxt: lex = "START"
    if lab == "AO" and nxt == ["R"]: lex = "NORTH/FORCE"
    if lab == "EH" and nxt == ["R"]: lex = "SQUARE"
    if lab == "IH" and nxt == ["R"]: lex = "NEAR"
    r = dict(token_id=len(rows) + 1, list_no=wi, word=word, take=("retake" if ret else ("first" if seen[word] == 1 else "repeat")),
             word_start=round(iv.minTime, 3), word_end=round(iv.maxTime, 3), word_dur_ms=round((iv.maxTime - iv.minTime) * 1000),
             mfa_phones=chosen, mfa_variant_matches=match, GA_ref=" / ".join(US[word][:2]),
             IndE_ref=" / ".join(IN[word][:2]) if word in IN else "(not in IndE dict)",
             stressed_vowel_lexset=lex, arpa_vowel=lab, vowel_phone=v.mark if v else "")
    if v:
        a, b = v.minTime, v.maxTime; d = b - a
        r.update(v_start=round(a, 3), v_end=round(b, 3), v_dur_ms=round(d * 1000))
        for pct in (20, 50, 80):
            t = a + d * pct / 100
            for fn in (1, 2, 3):
                x = fm.get_value_at_time(fn, t); r[f"F{fn}_{pct}"] = round(x) if x == x else ""
        f0 = [pitch.get_value_at_time(a + d * q) for q in np.linspace(.2, .8, 7)]; f0 = [x for x in f0 if x == x]
        r["F0_mean"] = round(float(np.mean(f0))) if f0 else ""
    if v and (v.maxTime - v.minTime) < 0.04:
        note = (note + "; " if note else "") + "vowel <40 ms in alignment"
    r["note"] = note; rows.append(r)
keys = list(dict.fromkeys(k2 for r in rows for k2 in r))
with open(C.MEASUREMENTS, "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
print("tokens", len(rows), "| fallbacks", sum(1 for r in rows if r["note"]))
