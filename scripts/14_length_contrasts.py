"""Stage 14. Duration of long/short vowel pairs (IndE preserves length distinctions)."""
from _common import C
import json, unicodedata, numpy as np, pandas as pd, textgrid, parselmouth
from scipy import stats
R={}
m=pd.read_csv(C.MEASUREMENTS)
m=m[(m["take"]!="retake")&(m.v_dur_ms>=C.MIN_VOWEL_MS)]
u=m.rename(columns={"stressed_vowel_lexset":"Lexical set","v_dur_ms":"Duration (ms)","F1_50":"F1 50%","F2_50":"F2 50%"})
# (a) duration contrasts
def wt(a,b):
    A=u[u["Lexical set"]==a]["Duration (ms)"]; B=u[u["Lexical set"]==b]["Duration (ms)"]; t=stats.ttest_ind(A,B,equal_var=False)
    return dict(a=a,b=b,n_a=len(A),n_b=len(B),mean_a=round(A.mean()),mean_b=round(B.mean()),ratio=round(A.mean()/B.mean(),2),t=round(t.statistic,2),p=float(t.pvalue))
R["durations"]=[wt("THOUGHT","LOT"),wt("FLEECE","KIT"),wt("TRAP","DRESS"),wt("GOOSE","FOOT")]
for x in R["durations"]: print(x)
pd.DataFrame(R["durations"]).to_csv(C.TABLES/"length_contrasts.csv",index=False)
# STRUT vs schwa-like centre: compare STRUT position with NURSE (central) and LOT
for s in ("STRUT","LOT","THOUGHT","NURSE"): print(s, round(u[u["Lexical set"]==s]["F1 50%"].mean()), round(u[u["Lexical set"]==s]["F2 50%"].mean()))
json.dump(R,open(C.TABLES/"results_length.json","w"),indent=1)
