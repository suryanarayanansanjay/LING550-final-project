"""Stage 8. Narrow IPA transcription of each target word, starting from the phones of the
combined alignment and adding acoustic detail:
  aspiration from VOT (>= 30 ms), r-colouring from F3 (stage 7 criterion), FACE/GOAT
  monophthong vs diphthong from glide (< 423 Hz), nasalised vowels before coda nasals,
  and primary stress. -> build/narrow.json"""
import json
import numpy as np, pandas as pd, parselmouth, textgrid
from parselmouth.praat import call
from _common import C, strip_diacritics, formant_object

t = pd.read_csv(C.MEASUREMENTS); P = textgrid.TextGrid.fromFile(str(C.ALIGN_COMBINED))[1]
rt = pd.read_csv(C.TABLES / "rhotic_tokens.csv")
coda = rt[rt.context != "prevocalic r (control)"]
snd = parselmouth.Sound(str(C.WAV)); fm = formant_object(snd)
hp = call(snd, "Filter (pass Hann band)", 2000, 8000, 100); pitch = snd.to_pitch_cc(0.002, 75, 400)
V0 = "iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ"; isv = lambda p: p[0] in V0
NAS = {"m", "n", "ŋ", "ɲ", "ɳ", "m̩", "n̩"}
VLS = ("p", "t", "k", "c", "ʈ")
LIQ = ("l", "ɫ", "ɹ", "ɾ", "w", "ʋ", "j", "ʎ")
base = lambda p: strip_diacritics(p).replace("ʰ", "").replace("ʷ", "").replace("ʲ", "").replace("ː", "")
# MFA symbols -> IPA used in the transcription
DIPH = {"c": "k̟", "cʰ": "k̟ʰ", "cʷ": "k̟ʷ", "ɟ": "ɡ̟", "ʎ": "l", "ej": "eɪ", "aj": "aɪ", "aw": "aʊ", "ow": "oʊ", "ɔj": "ɔɪ", "oj": "oɪ", "əw": "əʊ"}


def vot_at(st, nxt_end):
    a = st.minTime - 0.04; b = nxt_end
    seg = hp.extract_part(a, b, parselmouth.WindowShape.RECTANGULAR, 1, True)
    I = seg.to_intensity(400, 0.001, False); ts = np.array(I.xs()); v = I.values[0]; dv = np.diff(v)
    k = np.argmax(np.where(ts[:-1] <= st.maxTime + 0.01, dv, -1e9)); burst = ts[k]; x = burst + 0.003
    while x < b:
        if all(pitch.get_value_at_time(x + j * 0.002) == pitch.get_value_at_time(x + j * 0.002) for j in range(8)):
            return round((x - burst) * 1000)
        x += 0.001
    return None


def legal_onset(cs):
    """Can this consonant sequence begin an English syllable? Used to place the stress mark."""
    b = [base(c) for c in cs]
    if len(b) == 1: return True
    if len(b) == 2:
        return ((b[0] in "pbtdkgɡfθʃʈɖcɟ" or b[0] == "t̪") and b[1] in LIQ) or \
               (b[0] == "s" and b[1] in ("p", "t", "k", "c", "ʈ", "m", "n", "l", "w", "ʋ", "j", "f"))
    if len(b) == 3: return b[0] == "s" and b[1] in ("p", "t", "k", "c", "ʈ") and b[2] in ("l", "ɹ", "ɾ", "j", "w", "ʋ")
    return False


out = {}
for _, r in t.iterrows():
    ph = [p for p in P if p.minTime >= r.word_start - 0.002 and p.maxTime <= r.word_end + 0.002 and p.mark]
    sy = [p.mark for p in ph]; basis = []
    nv = sum(1 for s in sy if isv(s))
    si = next((i for i, p in enumerate(ph) if abs(p.minTime - r.v_start) < 1e-3), None) if r.v_start == r.v_start else None
    on = si                                       # first consonant of the stressed syllable
    if si is not None:
        j = si
        while j - 1 >= 0 and not isv(sy[j - 1]) and legal_onset(sy[j - 1:si]): j -= 1
        on = j
    sym = [DIPH.get(s, s) for s in sy]
    # aspiration: voiceless stop at the start of the word or of the stressed syllable
    for i in sorted({0, on} if on is not None else {0}):
        if i >= len(sy) or not sy[i].startswith(VLS) or sy[i].startswith("tʃ"): continue
        if i > 0 and base(sy[i - 1]) == "s": sym[i] = sym[i].replace("ʰ", ""); basis.append("sC: unaspirated"); continue
        if i + 1 >= len(ph): continue
        vt = vot_at(ph[i], ph[i + 1].maxTime)
        if vt is None or vt < 10: basis.append("VOT unmeasurable"); continue
        asp = vt >= C.ASPIRATION_VOT_MS; stem = sym[i].replace("ʰ", "")
        if asp and not isv(sy[i + 1]) and base(sy[i + 1]) in LIQ:
            sym[i] = stem; sym[i + 1] = sym[i + 1] + "̥"; basis.append(f"VOT {vt} ms: devoiced {base(sy[i + 1])}")
        else:
            sym[i] = stem + ("ʰ" if asp else ""); basis.append(f"VOT {vt} ms: {'aspirated' if asp else 'unaspirated'}")
    for i, s in enumerate(sy):
        if s.startswith("t̪") and (i == 0 or i == on) and "VOT" not in " ".join(basis) and i + 1 < len(ph):
            vt = vot_at(ph[i], ph[i + 1].maxTime)
            if vt and vt >= C.ASPIRATION_VOT_MS: sym[i] = "t̪ʰ"; basis.append(f"VOT {vt} ms: aspirated")
    # nasalization: vowel before a tautosyllabic nasal
    for i, s in enumerate(sy[:-1]):
        if isv(s) and sy[i + 1] in NAS and (i + 2 == len(sy) or not isv(sy[i + 2])):
            sym[i] = sym[i][0] + "̃" + sym[i][1:]
    if any("̃" in x for x in sym): basis.append("nasalised before coda nasal")
    # r-colouring: postvocalic /r/ tokens measured in stage 7 (F3 below the criterion)
    ct = coda[coda.token_id == r.token_id]
    for _, c in ct.iterrows():
        basis.append(f"F3 {c.F3_low} Hz: {'r-coloured' if c.r_coloured else 'no r-colouring'}")
    if len(ct) and not ct.r_coloured.any():
        for i, s in enumerate(sy):
            if s in ("ɚ", "ɝ", "ɝː"): sym[i] = {"ɚ": "ə", "ɝ": "ɜ", "ɝː": "ɜː"}[s]
            elif base(s) == "ɹ" and i > 0 and isv(sy[i - 1]) and (i == len(sy) - 1 or not isv(sy[i + 1])): sym[i] = ""
    elif len(ct) and not any(base(x)[:1] in ("ɹ", "ɾ") or any(ch in x for ch in "ɚɝ˞") for x in sym):
        end = ct[ct.r_coloured == 1].end.max()
        i = max(i for i, p in enumerate(ph) if isv(sy[i]) and p.minTime < end)
        sym[i] = sym[i][0] + "˞" + sym[i][1:]
    # FACE and GOAT: monophthong or diphthong by glide (F1/F2 distance from 20% to 80%)
    if r.stressed_vowel_lexset in ("FACE", "GOAT") and si is not None:
        glide = float(np.hypot(r.F1_80 - r.F1_20, r.F2_80 - r.F2_20))
        mono = glide < C.GLIDE_THRESHOLD_HZ; v = "e" if r.stressed_vowel_lexset == "FACE" else "o"
        nas = "̃" if "̃" in sym[si] else ""
        sym[si] = v + nas + ("ː" if mono else ("ɪ" if v == "e" else "ʊ"))
        basis.append(f"glide {int(glide)} Hz: {'monophthong' if mono else 'diphthong'}")
    per = [[round(p.minTime, 4), round(p.maxTime, 4), p.mark, ("ˈ" if (nv > 1 and i == on) else "") + sym[i]] for i, p in enumerate(ph)]
    if nv > 1 and on is not None: sym.insert(on, "ˈ")
    out[int(r.token_id)] = dict(ipa="[" + "".join(sym) + "]", basis="; ".join(dict.fromkeys(basis)), phones=per)
json.dump(out, open(C.NARROW, "w"), ensure_ascii=False, indent=0)
print("transcribed", len(out), "words")
