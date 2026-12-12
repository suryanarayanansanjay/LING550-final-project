"""Stage 7. Rhoticity: 10th-percentile F3 in every postvocalic /r/ context (from the GA
alignment), the no-/r/ baseline and the r-colouring criterion."""
from _common import C, frame_targets, formant_object
import json, numpy as np, pandas as pd, textgrid, parselmouth, pyreadr
from scipy import stats
OUT=str(C.TABLES)+"/"
snd=parselmouth.Sound(str(C.WAV)); fm=formant_object(snd)
d=pd.read_csv(C.MEASUREMENTS); 
from _common import V0
isv=lambda p:p[0] in V0
GA=frame_targets(C.ALIGN_GA)
def f3low(a,b):
    ts=np.arange(a+0.1*(b-a),b-0.1*(b-a)+1e-9,0.005)
    f2=np.array([fm.get_value_at_time(2,t) for t in ts]); f3=np.array([fm.get_value_at_time(3,t) for t in ts])
    ok=(f3==f3)&(f2==f2)&(f3-f2>150)
    v=f3[ok]; return float(np.percentile(v,10)) if len(v)>=2 else np.nan
rows=[]; base=[]
for (_,r),(w,ph) in zip(d.iterrows(),GA):
    assert w.mark==r.word
    m=[p.mark for p in ph]; has_r=any(x in("ɚ","ɝ","ɹ","ɾ") for x in m)
    if r["take"]=="retake": continue
    if not has_r and r.v_dur_ms>=40 and r.F3_50==r.F3_50:
        base.append(dict(word=r.word,F3=f3low(r.v_start,r.v_end),F3_mid=r.F3_50))
    for i,p in enumerate(ph):
        s=p.mark
        if s in("ɚ","ɝ"):
            span=(p.minTime,p.maxTime); ctx="NURSE (stressed ɝ)" if s=="ɝ" else "lettER (unstressed ɚ)"
        elif s=="ɹ" and i>0 and isv(m[i-1]) and (i==len(m)-1 or not isv(m[i+1])):
            span=(ph[i-1].minTime,p.maxTime); ctx="vowel + coda r"
        elif s=="ɹ" and i+1<len(m) and isv(m[i+1]):
            span=(p.minTime,p.maxTime+0.3*(ph[i+1].maxTime-ph[i+1].minTime)); ctx="prevocalic r (control)"
        else: continue
        pos="prevocalic" if ctx.startswith("prevocalic") else ("word-final" if i==len(m)-1 else "pre-consonantal")
        rows.append(dict(token_id=int(r.token_id),list_no=int(r.list_no),word=r.word,GA_phones=" ".join(m),context=ctx,position=pos,start=round(span[0],3),end=round(span[1],3),
                         F3_low=round(f3low(*span))))
rt=pd.DataFrame(rows); B=pd.DataFrame(base)
bm,bs=B.F3.mean(),B.F3.std(); B.to_csv(OUT+"baseline_F3.csv",index=False)
h=pyreadr.read_r(str(C.H95))['h95']; h=h[h.type=="m"]
ga_er=h[h.vowel=="3'"].f3.mean(); ga_base=h[h.vowel!="3'"].f3.mean()
thr=int(round((bm+ga_er)/2))
rt["r_coloured"]=(rt.F3_low<thr).astype(int); rt["r_coloured_2000"]=(rt.F3_low<2000).astype(int)
rt.to_csv(OUT+"rhotic_tokens.csv",index=False)
coda=rt[rt.context!="prevocalic r (control)"]
S={"baseline_F3_mean":round(bm),"baseline_F3_sd":round(bs),"baseline_n":len(B),"GA_er_F3":round(ga_er),"GA_nonr_F3":round(ga_base),
   "midpoint_threshold_check":round((bm+ga_er)/2),"threshold":thr,
   "coda_n":len(coda),"coda_rcol_n":int(coda.r_coloured.sum()),"coda_rcol_pct":round(100*coda.r_coloured.mean(),1),
   "coda_F3_mean":round(coda.F3_low.mean()),"coda_rcol_pct_2000":round(100*coda.r_coloured_2000.mean(),1),"coda_rcol_n_2000":int(coda.r_coloured_2000.sum()),"coda_F3_sd":round(coda.F3_low.std())}
t=stats.ttest_ind(coda.F3_low.dropna(),B.F3.dropna(),equal_var=False); S["coda_vs_base_t"]=round(t.statistic,2); S["coda_vs_base_p"]=float(t.pvalue)
by=rt.groupby("context").agg(n=("F3_low","size"),F3_mean=("F3_low","mean"),F3_sd=("F3_low","std"),pct_rcol=("r_coloured","mean")).round(3)
by["pct_rcol"]*=100; S["by_context"]=by.round(1).reset_index().to_dict("records")
bp=coda.groupby("position").agg(n=("F3_low","size"),F3_mean=("F3_low","mean"),pct_rcol=("r_coloured","mean")); bp["pct_rcol"]*=100
S["by_position"]=bp.round(1).reset_index().to_dict("records")
S["rcol_words"]=coda[coda.r_coloured==1][["word","context","F3_low"]].values.tolist()
json.dump(S,open(OUT+"results_rhotic.json","w"),indent=1,ensure_ascii=False,default=float)
print(json.dumps(S,indent=1,ensure_ascii=False,default=float))
