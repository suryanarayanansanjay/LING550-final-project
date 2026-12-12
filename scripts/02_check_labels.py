"""Stage 2 (diagnostic, optional). Recognise selected chunks against the word list with
PocketSphinx to find where the chunk order drifts from the list (retakes, a sentence
split by a pause, two sentences merged). The corrected mapping is written into stage 3.
Usage: python scripts/02_check_labels.py 44 45 46 55 56 57"""
import json, os, sys, tempfile, time
import numpy as np, parselmouth
from pocketsphinx import Decoder, get_model_path
from _common import C, words

mp = get_model_path()
W = words()
cmu = set(l.split()[0] for l in open(os.path.join(mp, "en-us", "cmudict-en-us.dict")))
alts = "|".join(w for w in W if w in cmu)
gram = os.path.join(tempfile.gettempdir(), "ling550_words.jsgf")
open(gram, "w").write("#JSGF V1.0;\ngrammar g;\npublic <s> = [i] [say] <w> [again] [i] [say] [<w>] [again];\n"
                      f"<w> = ({alts});\n")
dec = Decoder(hmm=os.path.join(mp, "en-us", "en-us"), dict=os.path.join(mp, "en-us", "cmudict-en-us.dict"),
              jsgf=gram, loglevel="FATAL", beam=1e-40, wbeam=1e-30)
m = json.load(open(C.SEGMENTS))["segments"]
snd = parselmouth.Sound(str(C.WAV)).resample(16000)
for i in [int(a) for a in sys.argv[1:]]:
    x = m[i - 1]; t = time.time()
    p = snd.extract_part(x["start"] - 0.1, x["end"] + 0.1, parselmouth.WindowShape.RECTANGULAR, 1, False)
    a = (np.clip(p.values[0], -1, 1) * 32767).astype(np.int16).tobytes()
    dec.start_utt(); dec.process_raw(a, full_utt=True); dec.end_utt()
    h = dec.hyp().hypstr if dec.hyp() else ""
    print(x["idx"], x["word"], "|", h, "| %.1fs" % (time.time() - t), flush=True)
