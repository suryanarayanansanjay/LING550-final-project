"""Stage 1. Split the recording at pauses of 0.3 s or more (Praat silence detection,
-30 dB) into 300 sentence chunks and write build/segments.json."""
import json, re
import numpy as np, parselmouth
from parselmouth.praat import call
from _common import C, words

snd = parselmouth.Sound(str(C.WAV))
tg = call(snd, "To TextGrid (silences)", 100, 0, -30, 0.08, 0.05, "sil", "snd")
n = call(tg, "Get number of intervals", 1)
iv = [(call(tg, "Get start time of interval", 1, i), call(tg, "Get end time of interval", 1, i),
       call(tg, "Get label of interval", 1, i)) for i in range(1, n + 1)]
long_sil = [(a, b) for a, b, l in iv if l == "sil" and b - a >= 0.3]
segs = [(long_sil[i][1], long_sil[i + 1][0]) for i in range(len(long_sil) - 1)]
W = words()
assert len(segs) == 300, len(segs)
meta = [dict(idx=k, word=w, start=a, end=b, dur=b - a) for k, ((a, b), w) in enumerate(zip(segs, W), 1)]
json.dump(dict(duration=snd.duration, segments=meta), open(C.SEGMENTS, "w"), indent=0)
syl = [max(1, len(re.findall(r"[aeiouy]+", m["word"]))) for m in meta]
print("chunks:", len(meta), "| r(duration, vowel letters) = %.2f" % np.corrcoef(syl, [m["dur"] for m in meta])[0, 1])
print("Chunks are labelled in list order here; stage 3 corrects the order using the checks from stage 2.")
