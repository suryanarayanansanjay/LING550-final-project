"""Stage 16. F3 lowering into retroflex vs alveolar closures (F3 at vowel midpoint vs the
last 5-25 ms before the closure)."""
from _common import C, formant_object
import json, unicodedata, numpy as np, pandas as pd, textgrid, parselmouth
from scipy import stats
snd=parselmouth.Sound(str(C.WAV)); fm=formant_object(snd)
tg=textgrid.TextGrid.fromFile(str(C.TEXTGRID_OUT)); T={t.name:t for t in tg}
W=[i for i in T["word"] if i.mark]; L=[i for i in T["list item"] if i.mark]
strip=lambda s:"".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c)).replace("ˈ","")
V0="iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ"; isv=lambda s:len(strip(s))>0 and strip(s)[0] in V0
def ph(tier,a,b): return [p for p in T[tier] if p.mark and a-0.15<=(p.minTime+p.maxTime)/2<=b+0.15]
def fmed(n,a,b):
    v=[fm.get_value_at_time(n,t) for t in np.arange(a,b,0.002)]; v=[x for x in v if x==x]; return float(np.median(v)) if v else np.nan
rows=[]
for w,li in zip(W,L):
    if "retake" in li.mark: continue
    g=ph("IPA phones",w.minTime,w.maxTime)
    for i in range(len(g)-1):
        v,c=g[i],g[i+1]; cs=c.mark.replace("ˈ","")
        if not isv(v.mark) or ("t̪" in cs or "d̪" in cs): continue
        b=strip(cs).replace("ʰ","").replace("ʲ","").replace("ʷ","")
        if b not in("ʈ","ɖ","t","d"): continue
        dur=v.maxTime-v.minTime
        if dur<0.05: continue
        mid=fmed(3,v.minTime+0.4*dur,v.minTime+0.6*dur); off=fmed(3,v.maxTime-0.025,v.maxTime-0.005)
        mid2=fmed(2,v.minTime+0.4*dur,v.minTime+0.6*dur); off2=fmed(2,v.maxTime-0.025,v.maxTime-0.005)
        rows.append(dict(list_no=int(li.mark.split()[0]),word=w.mark,vowel=v.mark,stop=cs,place="retroflex" if b in("ʈ","ɖ") else "alveolar",
                         F3_mid=round(mid),F3_offset=round(off),dF3=round(off-mid),dF2=round(off2-mid2),vowel_ms=round(dur*1000)))
d=pd.DataFrame(rows).dropna(); d.to_csv(C.TABLES/"retroflex_F3.csv",index=False)
g=d.groupby("place").agg(n=("dF3","size"),dF3=("dF3","mean"),sd=("dF3","std"),dF2=("dF2","mean")).round(0); print(g)
a=d[d.place=="retroflex"].dF3; b=d[d.place=="alveolar"].dF3; t=stats.ttest_ind(a,b,equal_var=False); print("Welch",round(t.statistic,2),t.pvalue)
o1=stats.ttest_1samp(a,0); o2=stats.ttest_1samp(b,0); print("one-sample retroflex:",o1); print("one-sample alveolar:",o2)
json.dump(dict(by_place=g.reset_index().to_dict("records"),welch_t=round(t.statistic,2),welch_p=float(t.pvalue),
    retroflex_t=float(o1.statistic),retroflex_p=float(o1.pvalue),alveolar_t=float(o2.statistic),alveolar_p=float(o2.pvalue)),open(C.TABLES/"results_retroflex.json","w"),indent=1)
