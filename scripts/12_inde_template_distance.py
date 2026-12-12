"""Stage 12. Word-level distance (Levenshtein, broad phones) between my transcription and the
GA and IndE dictionary forms aligned to my recording."""
from _common import C
import textgrid, unicodedata, json, pandas as pd, numpy as np
tg=textgrid.TextGrid.fromFile(str(C.TEXTGRID_OUT))
T={t.name:t for t in tg}
W=[i for i in T["word"] if i.mark]; L=[i for i in T["list item"] if i.mark]
def phones(tier,a,b): return [p for p in T[tier] if p.mark and a-0.15<=(p.minTime+p.maxTime)/2<=b+0.15]
DIPH={"aj":"aɪ","ej":"eɪ","aw":"aʊ","ow":"oʊ","ɔj":"ɔɪ","oj":"oɪ","əw":"əʊ"}
def norm(s):
    s=s.replace("ˈ","")
    s=DIPH.get(s,s)
    s=s.replace("t̪","T").replace("d̪","D")
    s="".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c))
    s=s.replace("ʰ","").replace("ʲ","").replace("ʷ","").replace("˞","").replace("ː","")
    s={"c":"k","ɟ":"g","ʎ":"l","ɡ":"g","ɚ":"əɹ","ɝ":"ɜɹ"}.get(s,s)
    return s
def seq(ph): 
    out=[]
    for p in ph:
        n=norm(p.mark)
        if n=="∅" or n=="": continue
        if n in("əɹ","ɜɹ"): out+= [n[0],"ɹ"]
        else: out.append(n)
    return out
def lev(a,b):
    D=np.zeros((len(a)+1,len(b)+1),int); D[:,0]=range(len(a)+1); D[0,:]=range(len(b)+1)
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1): D[i,j]=min(D[i-1,j]+1,D[i,j-1]+1,D[i-1,j-1]+(a[i-1]!=b[j-1]))
    return int(D[-1,-1])
rows=[]
for w,li in zip(W,L):
    if "retake" in li.mark: continue
    me=seq(phones("IPA phones",w.minTime,w.maxTime)); ga=seq(phones("GA (MFA)",w.minTime,w.maxTime)); ind=seq(phones("IndE (MFA)",w.minTime,w.maxTime))
    dg,di=lev(me,ga),lev(me,ind)
    rows.append(dict(list_no=int(li.mark.split()[0]),word=w.mark,me=" ".join(me),GA=" ".join(ga),IndE=" ".join(ind),d_GA=dg,d_IndE=di,
        n=len(me),closer="IndE" if di<dg else ("GA" if dg<di else "tie"),exact_IndE=int(di==0),exact_GA=int(dg==0)))
r=pd.DataFrame(rows); r.to_csv(C.TABLES/"inde_template_distance.csv",index=False)
print(len(r)); print(r.closer.value_counts()); print("exact IndE",r.exact_IndE.sum(),"exact GA",r.exact_GA.sum())
print("mean dist GA %.2f IndE %.2f; per-phone GA %.3f IndE %.3f"%(r.d_GA.mean(),r.d_IndE.mean(),r.d_GA.sum()/r.n.sum(),r.d_IndE.sum()/r.n.sum()))
from scipy import stats; wx=stats.wilcoxon(r.d_GA,r.d_IndE); print(wx)
json.dump(dict(n=len(r),closer=r.closer.value_counts().to_dict(),exact_IndE=int(r.exact_IndE.sum()),exact_GA=int(r.exact_GA.sum()),
    per_phone_GA=r.d_GA.sum()/r.n.sum(),per_phone_IndE=r.d_IndE.sum()/r.n.sum(),wilcoxon_stat=float(wx.statistic),wilcoxon_p=float(wx.pvalue)),open(C.TABLES/"results_template.json","w"),indent=1)
