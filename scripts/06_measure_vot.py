"""Stage 6. Voice onset time of word-initial voiceless stops: burst = steepest rise in
2-8 kHz intensity, voicing onset = first of eight consecutive voiced 2 ms pitch frames.
-> build/vot.csv"""
import numpy as np, pandas as pd, parselmouth, textgrid
from parselmouth.praat import call
from _common import C, V0

t = pd.read_csv(C.MEASUREMENTS); P = textgrid.TextGrid.fromFile(str(C.ALIGN_COMBINED))[1]
snd = parselmouth.Sound(str(C.WAV))
hp = call(snd, "Filter (pass Hann band)", 2000, 8000, 100)
pitch = snd.to_pitch_cc(0.002, 75, 400)
VL = ("p", "t", "k", "c", "ʈ")
rows = []
for _, r in t.iterrows():
    ph = [p for p in P if p.minTime >= r.word_start - 0.002 and p.maxTime <= r.word_end + 0.002 and p.mark]
    if not ph or not ph[0].mark.startswith(VL) or ph[0].mark.startswith("tʃ"): continue
    st = ph[0]; nxt = ph[1] if len(ph) > 1 else None
    a = st.minTime - 0.04; b = nxt.maxTime if nxt else st.maxTime
    seg = hp.extract_part(a, b, parselmouth.WindowShape.RECTANGULAR, 1, True)
    I = seg.to_intensity(400, 0.001, False); ts = np.array(I.xs()); v = I.values[0]
    k = np.argmax(np.where(ts[:-1] <= st.maxTime + 0.01, np.diff(v), -1e9)); burst = ts[k]
    tv = None; x = burst + 0.003
    while x < b:
        if all(pitch.get_value_at_time(x + j * 0.002) == pitch.get_value_at_time(x + j * 0.002) for j in range(8)): tv = x; break
        x += 0.001
    vot = round((tv - burst) * 1000) if tv else None
    nm = nxt.mark if nxt else ""
    ctx = ("θ word (dental stop)" if st.mark.startswith("t̪") else "before vowel" if nm[:1] in V0
           else "cluster (+l/r/w)" if nm[:1] in "lɹɾwʋjʎ" else "other")
    rows.append(dict(token_id=r.token_id, list_no=r.list_no, word=r.word, take=r["take"], stop=st.mark, next_phone=nm,
                     context=ctx, burst_s=round(burst, 4), voicing_onset_s=round(tv, 4) if tv else None, VOT_ms=vot,
                     auto_class=("aspirated [ʰ]" if vot and vot >= C.ASPIRATION_VOT_MS else "unaspirated" if vot is not None else ""),
                     note="retake" if r["take"] == "retake" else ("" if (vot is not None and 10 <= vot <= 150) else "check by hand")))
v = pd.DataFrame(rows); v.to_csv(C.VOT, index=False)
print("stops", len(v), "| before a vowel", int((v.context == "before vowel").sum()))
