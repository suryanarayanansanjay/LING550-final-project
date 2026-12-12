"""Stage 9. Vowel quality: Lobanov normalization, comparison with GA (Hillenbrand et al., 1995,
45 men), Pillai scores, duration ratios and FACE/GOAT glide."""
from _common import C
import json, re, numpy as np, pandas as pd, textgrid, parselmouth, pyreadr
from scipy import stats
OUT=str(C.TABLES)+"/"
d=pd.read_csv(C.MEASUREMENTS); d=d[d["take"]!="retake"].copy()
d["include"]=(d.v_dur_ms>=C.MIN_VOWEL_MS).astype(int)
SETS12=["FLEECE","KIT","FACE","DRESS","TRAP","LOT","THOUGHT","GOAT","FOOT","GOOSE","STRUT","NURSE"]
XS={"i":"FLEECE","I":"KIT","e":"FACE","E":"DRESS","{":"TRAP","A":"LOT","O":"THOUGHT","o":"GOAT","U":"FOOT","u":"GOOSE","V":"STRUT","3'":"NURSE"}
R={}
# ---------- GA (Hillenbrand men)
h=pyreadr.read_r(str(C.H95))['h95']; h=h[h.type=="m"].copy(); h["set"]=h.vowel.map(XS)
for f in ("f1","f2"):
    g=h.groupby("speaker")[f]; h["z"+f]=(h[f]-g.transform("mean"))/g.transform("std")
GA=h.groupby("set").agg(F1=("f1","mean"),F2=("f2","mean"),F3=("f3","mean"),dur=("dur","mean"),zF1=("zf1","mean"),zF2=("zf2","mean"),sdz1=("zf1","std"),sdz2=("zf2","std"),n=("f1","size"))
R["GA_n_speakers"]=int(h.speaker.nunique())
# ---------- me: Lobanov over the 12 category means
u=d[d.include==1]
cm=u[u.stressed_vowel_lexset.isin(SETS12)].groupby("stressed_vowel_lexset")[["F1_50","F2_50"]].mean()
mu=cm.mean(); sd=cm.std()
d["zF1"]=(d.F1_50-mu.F1_50)/sd.F1_50; d["zF2"]=(d.F2_50-mu.F2_50)/sd.F2_50
R["lobanov_me"]=dict(F1_mean=round(mu.F1_50,1),F1_sd=round(sd.F1_50,1),F2_mean=round(mu.F2_50,1),F2_sd=round(sd.F2_50,1))
u=d[d.include==1]
me=u.groupby("stressed_vowel_lexset").agg(n=("F1_50","size"),F1=("F1_50","mean"),F2=("F2_50","mean"),F3=("F3_50","mean"),sdF1=("F1_50","std"),sdF2=("F2_50","std"),dur=("v_dur_ms","mean"),zF1=("zF1","mean"),zF2=("zF2","mean"))
comp=me.loc[SETS12].join(GA,rsuffix="_GA")
comp["dF1"]=comp.F1-comp.F1_GA; comp["dF2"]=comp.F2-comp.F2_GA
comp["dzF1"]=comp.zF1-comp.zF1_GA; comp["dzF2"]=comp.zF2-comp.zF2_GA
comp["sF1"]=comp.dzF1/comp.sdz1; comp["sF2"]=comp.dzF2/comp.sdz2
comp["dist_z"]=np.sqrt(comp.dzF1**2+comp.dzF2**2)
comp["outside_GA"]=(comp.sF1.abs()>2)|(comp.sF2.abs()>2)
comp.round(3).to_csv(OUT+"vowel_comparison.csv")
print(comp[["n","F1","F2","F1_GA","F2_GA","dzF1","dzF2","sF1","sF2","dist_z","outside_GA"]].round(2).to_string())
# ---------- Pillai
def pillai(a,b):
    X=np.vstack([a,b]); g=np.r_[np.zeros(len(a)),np.ones(len(b))]; m=X.mean(0)
    H=sum(len(Xi)*np.outer(Xi.mean(0)-m,Xi.mean(0)-m) for Xi in (a,b))
    E=sum(((Xi-Xi.mean(0)).T@(Xi-Xi.mean(0))) for Xi in (a,b))
    V=np.trace(H@np.linalg.inv(H+E)); N=len(X); p=2
    F=(V/(1-V))*(N-p-1)/p; pv=1-stats.f.cdf(F,p,N-p-1); return V,F,pv,N
pairs=[("FLEECE","KIT"),("FACE","KIT"),("DRESS","TRAP"),("TRAP","BATH"),("LOT","THOUGHT"),("FOOT","GOOSE"),("STRUT","LOT")]
rows=[]
for a,b in pairs:
    A=u[u.stressed_vowel_lexset==a][["F1_50","F2_50"]].values; B=u[u.stressed_vowel_lexset==b][["F1_50","F2_50"]].values
    V,F,pv,N=pillai(A,B)
    row=dict(pair=f"{a}-{b}",n_a=len(A),n_b=len(B),pillai_me=round(V,3),F=round(F,2),df2=N-3,p=pv,
             dist_Hz=round(float(np.hypot(*(A.mean(0)-B.mean(0)))),0))
    if a in XS.values() and b in XS.values():
        GA_A=h[h.set==a][["zf1","zf2"]].values; GA_B=h[h.set==b][["zf1","zf2"]].values
        row["pillai_GA"]=round(pillai(GA_A,GA_B)[0],3)
    rows.append(row)
pil=pd.DataFrame(rows); pil.to_csv(OUT+"pillai.csv",index=False); print(pil.to_string())
# duration ratios
dr=[]
for a,b in [("FLEECE","KIT"),("GOOSE","FOOT")]:
    dr.append(dict(pair=f"{a}/{b}",me=round(me.loc[a,"dur"]/me.loc[b,"dur"],2) if b!="FOOT" else None,GA=round(GA.loc[a,"dur"]/GA.loc[b,"dur"],2),
                   me_a=round(me.loc[a,"dur"]),me_b=round(me.loc[b,"dur"]),GA_a=round(GA.loc[a,"dur"]),GA_b=round(GA.loc[b,"dur"])))
R["duration_ratios"]=dr
# ---------- trajectories
tr=u.assign(dF1=u.F1_80-u.F1_20,dF2=u.F2_80-u.F2_20); tr["len"]=np.hypot(tr.dF1,tr.dF2)
T=tr[tr.stressed_vowel_lexset.isin(["FACE","GOAT","PRICE","MOUTH","CHOICE","FLEECE","GOOSE"])].groupby("stressed_vowel_lexset").agg(n=("len","size"),len_mean=("len","mean"),len_sd=("len","std"),dF1=("dF1","mean"),dF2=("dF2","mean"),F1_20=("F1_20","mean"),F2_20=("F2_20","mean"),F1_80=("F1_80","mean"),F2_80=("F2_80","mean")).round(0)
T.to_csv(OUT+"trajectories.csv"); print(T.to_string())
a=tr[tr.stressed_vowel_lexset.isin(["FACE","GOAT"])].len; b=tr[tr.stressed_vowel_lexset.isin(["PRICE","MOUTH","CHOICE"])].len
t_=stats.ttest_ind(a,b,equal_var=False); R["traj_test"]=dict(mono_mean=round(a.mean()),diph_mean=round(b.mean()),t=round(t_.statistic,2),p=float(t_.pvalue),df_n=(len(a),len(b)))
c=tr[tr.stressed_vowel_lexset.isin(["FLEECE","GOOSE"])].len
t2=stats.ttest_ind(a,c,equal_var=False); R["traj_vs_FLEECE_GOOSE"]=dict(FG_mean=round(c.mean()),t=round(t2.statistic,2),p=float(t2.pvalue))
json.dump(R,open(OUT+"results_vowels.json","w"),indent=1,default=float); print(json.dumps(R,indent=1,default=float))
d.to_csv(OUT+"vowel_tokens.csv",index=False)
