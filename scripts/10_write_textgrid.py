"""Stage 10. Praat TextGrid with the target words only. Tiers: word, GA (MFA),
IndE (MFA), IPA phones, IPA word, list item. -> results/SuryanarayananSanjay_aligned.TextGrid"""
import json
import pandas as pd, textgrid
from _common import C, frame_targets

n = json.load(open(C.NARROW)); d = pd.read_csv(C.MEASUREMENTS)
US = frame_targets(C.ALIGN_GA); IN = frame_targets(C.ALIGN_INDE)
assert len(US) == len(IN) == len(d) == 302, (len(US), len(IN))
mx = round(json.load(open(C.SEGMENTS))["duration"], 5)
T = {k: textgrid.IntervalTier(k, 0, mx) for k in ["word", "GA (MFA)", "IndE (MFA)", "IPA phones", "IPA word", "list item"]}
for (_, r), (wu, pu), (wi, pi) in zip(d.iterrows(), US, IN):
    assert wu.mark == wi.mark == r.word, (wu.mark, wi.mark, r.word)
    k = str(r.token_id)
    T["word"].add(r.word_start, r.word_end, r.word)
    for p in pu: T["GA (MFA)"].add(p.minTime, p.maxTime, p.mark)
    for p in pi: T["IndE (MFA)"].add(p.minTime, p.maxTime, p.mark)
    for a, b, m, x in n[k]["phones"]: T["IPA phones"].add(a, b, x if x else "∅")
    T["IPA word"].add(r.word_start, r.word_end, n[k]["ipa"])
    T["list item"].add(r.word_start, r.word_end, f"{r.list_no:03d}" + (" retake" if r['take'] == "retake" else ""))
out = textgrid.TextGrid(maxTime=mx)
for t in T.values(): out.append(t)
out.write(str(C.TEXTGRID_OUT))
print("tiers:", [(t.name, sum(1 for i in t if i.mark)) for t in out])
