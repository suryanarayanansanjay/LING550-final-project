"""Stage 3. Corrected chunk -> word mapping, utterance TextGrid for MFA, and the three
pronunciation dictionaries (GA, IndE with five hand entries, and both combined)."""
import json
import parselmouth, textgrid
from _common import C, words

seg = json.load(open(C.SEGMENTS)); m = seg["segments"]; W = words()
# Chunk order found with stage 2: two retakes, one sentence split by a pause, three merged pairs.
mp = {}
for c in range(1, 301):
    if c <= 44: mp[c] = [c]
    elif c == 45: mp[c] = [44]                 # inquiry, retake
    elif 46 <= c <= 55: mp[c] = [c - 1]
    elif c in (56, 57): mp[c] = [55]           # meeting, split by a pause
    elif 58 <= c <= 183: mp[c] = [c - 2]
    elif c == 184: mp[c] = [182, 183]          # beg + grocery
    elif 185 <= c <= 186: mp[c] = [c - 1]
    elif c == 187: mp[c] = [186, 187]          # tattoo + universe
    elif 188 <= c <= 208: mp[c] = [c]
    elif c == 209: mp[c] = [209, 210]          # lightning + aisle
    elif 210 <= c <= 231: mp[c] = [c + 1]
    else: mp[c] = [c]                          # 232 = pool, retake
utts = []; c = 1
while c <= 300:
    a = m[c - 1]["start"]; b = m[c - 1]["end"]; ws = mp[c]
    if c == 56: b = m[56]["end"]; c += 1
    utts.append(dict(start=a, end=b, words=ws, retake=(c in (45, 232)))); c += 1
json.dump(dict(mp={str(k): v for k, v in mp.items()}, utts=utts), open(C.MAPPING, "w"), indent=0)

dur = seg["duration"]
tg = textgrid.TextGrid(maxTime=dur); t = textgrid.IntervalTier("sanjay", 0, dur)
for u in utts:
    t.add(max(0, u["start"] - 0.12), u["end"] + 0.12, " ".join(f"i say {W[w - 1]} again" for w in u["words"]))
tg.append(t); C.MFA_IN.mkdir(parents=True, exist_ok=True)
tg.write(str(C.MFA_IN / "full.TextGrid"))
parselmouth.Sound(str(C.WAV)).save(str(C.MFA_IN / "full.wav"), "WAV")   # 16-bit PCM WAV for MFA


def write_dict(sources, out):
    seen = set()
    with open(out, "w", encoding="utf8") as f:
        for src in sources:
            for line in open(src, encoding="utf8"):
                p = line.rstrip("\n").split("\t"); k = (p[0], p[-1])
                if k not in seen:
                    seen.add(k); f.write(p[0] + "\t" + p[-1] + "\n")


write_dict([C.DICT_US], C.DICT_US_ONLY)
write_dict([C.DICT_INDIA, C.INDE_ADDITIONS], C.DICT_INDIA_ONLY)
write_dict([C.DICT_US, C.DICT_INDIA], C.DICT_COMBINED)
print("utterances:", len(utts), "| words:", sum(len(u["words"]) for u in utts))
