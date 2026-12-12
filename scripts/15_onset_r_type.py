"""Stage 15. Type of onset /r/: approximant (F3 below the stage 7 criterion), tap (short
intensity dip) or weak/vocalic."""
from _common import C, formant_object
import json, unicodedata, numpy as np, pandas as pd, textgrid, parselmouth
from scipy import stats
snd=parselmouth.Sound(str(C.WAV))
I=snd.to_intensity(minimum_pitch=100,time_step=0.002)
fm=formant_object(snd)
tg=textgrid.TextGrid.fromFile(str(C.TEXTGRID_OUT)); T={t.name:t for t in tg}
W=[i for i in T["word"] if i.mark]; L=[i for i in T["list item"] if i.mark]
strip=lambda s:"".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c)).replace("ˈ","")
V0="iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ"; isv=lambda s:len(strip(s))>0 and strip(s)[0] in V0
def ph(tier,a,b): return [p for p in T[tier] if p.mark and a-0.15<=(p.minTime+p.maxTime)/2<=b+0.15]
def ival(a,b): 
    ts=np.arange(a,b,0.002); v=np.array([I.get_value(t) for t in ts]); return ts,v
def f3low(a,b):
    ts=np.arange(a+0.1*(b-a),b-0.1*(b-a)+1e-9,0.005); f2=np.array([fm.get_value_at_time(2,t) for t in ts]); f3=np.array([fm.get_value_at_time(3,t) for t in ts])
    ok=(f3==f3)&(f2==f2)&(f3-f2>150); return float(np.percentile(f3[ok],10)) if ok.sum()>=2 else np.nan
def classify(a,b):
    # a,b: window containing the rhotic; look for an abrupt intensity dip
    ts,v=ival(a-0.04,b+0.05); ok=v==v; ts,v=ts[ok],v[ok]
    inner=(ts>=a-0.005)&(ts<=b+0.005)
    if inner.sum()<3: return None
    k=np.argmin(np.where(inner,v,np.inf)); trough=v[k]; tt=ts[k]
    left=v[(ts>=tt-0.04)&(ts<tt)].max() if ((ts>=tt-0.04)&(ts<tt)).any() else np.nan
    right=v[(ts>tt)&(ts<=tt+0.04)].max() if ((ts>tt)&(ts<=tt+0.04)).any() else np.nan
    depth=min(left,right)-trough
    half=min(left,right)-depth/2; j=k; 
    while j>0 and v[j-1]<half: j-=1
    m=k
    while m<len(v)-1 and v[m+1]<half: m+=1
    width=(ts[m]-ts[j])*1000+2
    f3=f3low(a,b)
    typ="approximant" if (f3==f3 and f3<THR) else ("tap" if (depth>=C.TAP_DIP_DB and width<=C.TAP_MAX_MS) else "weak/vocalic")
    return dict(depth_dB=round(float(depth),1),dip_ms=round(float(width)),F3=round(f3) if f3==f3 else None,type=typ,t_trough=round(float(tt),3))
THR=json.load(open(C.TABLES/"results_rhotic.json"))["threshold"]   # 1935 Hz, stage 7
rows=[]
for w,li in zip(W,L):
    if "retake" in li.mark: continue
    g=ph("GA (MFA)",w.minTime,w.maxTime); m=[p.mark for p in g]
    for i,p in enumerate(g):
        s=strip(p.mark)
        if s not in("ɹ","ɚ","ɝ"): continue
        prev_v= (i==0) or isv(m[i-1]); next_v=(i+1<len(m) and isv(m[i+1])); final=(i==len(m)-1)
        if s=="ɹ" and next_v and prev_v: ctx="intervocalic onset /r/"
        elif s=="ɹ" and next_v: ctx="cluster onset /r/ (after C)"
        elif final: ctx="word-final /r/ (before 'again')"
        else: ctx="pre-consonantal /r/"
        if not ctx.endswith("onset /r/") and "onset" not in ctx: continue
        a,b=p.minTime,p.maxTime+0.3*(g[i+1].maxTime-g[i+1].minTime)
        c=classify(a,b)
        if c: rows.append(dict(list_no=int(li.mark.split()[0]),word=w.mark,GA_phones=" ".join(m),context=ctx,start=round(a,3),end=round(b,3),**c))
d=pd.DataFrame(rows); d.to_csv(C.TABLES/"onset_r_type.csv",index=False)
tab=pd.crosstab(d.context,d.type,margins=True); print(tab)
print(d.groupby("context")[["depth_dB","dip_ms","F3"]].median())
print(d[d.context=="intervocalic onset /r/"][["word","depth_dB","dip_ms","F3","type"]].to_string())
