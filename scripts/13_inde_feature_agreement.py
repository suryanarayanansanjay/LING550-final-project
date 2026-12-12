"""Stage 13. How often my transcription follows each feature specified by the IndE template."""
from _common import C
import textgrid, unicodedata, pandas as pd, re
tg=textgrid.TextGrid.fromFile(str(C.TEXTGRID_OUT)); T={t.name:t for t in tg}
W=[i for i in T["word"] if i.mark]; L=[i for i in T["list item"] if i.mark]
def ph(tier,a,b): return [p.mark for p in T[tier] if p.mark and a-0.15<=(p.minTime+p.maxTime)/2<=b+0.15]
strip=lambda s:"".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c))
V0="iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ"; isv=lambda s:len(strip(s).replace("ˈ",""))>0 and strip(s).replace("ˈ","")[0] in V0
m=pd.read_csv(C.MEASUREMENTS)
lex={(int(r.list_no),r.word):(r.stressed_vowel_lexset if r.stressed_vowel_lexset==r.stressed_vowel_lexset else None) for _,r in m.iterrows()}
F={}
def add(k,hit): F.setdefault(k,[0,0]); F[k][1]+=1; F[k][0]+=int(hit)
asp_ind=0; asp_me=0
for w,li in zip(W,L):
    if "retake" in li.mark: continue
    no=int(li.mark.split()[0]); me=[x.replace("ˈ","") for x in ph("IPA phones",w.minTime,w.maxTime)]; ind=ph("IndE (MFA)",w.minTime,w.maxTime); ls=lex.get((no,w.mark))
    if any(x[:1] in("ʈ","ɖ") for x in ind): add("IndE retroflex [ʈ ɖ] → mine retroflex", any(x[:1] in("ʈ","ɖ") for x in me))
    if "ʋ" in ind: add("IndE [ʋ] → mine [ʋ]", "ʋ" in me)
    if any(("t̪" in x) or ("d̪" in x) for x in ind): add("IndE dental [t̪ d̪] → mine dental", any(("t̪" in x) or ("d̪" in x) for x in me))
    if ls in("FACE","GOAT") and any(strip(x) in("e","o","eː","oː") or x in("eː","oː") for x in ind): add("IndE monophthong [eː oː] → mine monophthong", any(x.replace("̃","") in("eː","oː") for x in me))
    if "l" in ind or "ʎ" in ind: add("IndE clear [l] → mine clear [l]", ("l" in [strip(x) for x in me]) and ("ɫ" not in me))
    # coda rhotics in IndE template
    for i,x in enumerate(ind):
        if strip(x) in("ɹ","ɾ","r") and i>0 and isv(ind[i-1]) and (i==len(ind)-1 or not isv(ind[i+1])):
            add("IndE coda /r/ present → mine has coda rhotic", any(strip(y).replace("˞","") in("ɹ","ɾ") for y in me[max(0,i-1):]) or any("˞" in y or "ɚ" in y for y in me)); break
    asp_ind+=sum("ʰ" in x for x in ind); asp_me+=sum("ʰ" in x for x in me)
    if ls=="TRAP": F.setdefault("TRAP vowel in IndE template",{}); 
# unaspirated voiceless stops: singleton word-initial stops before a vowel (stage 6), VOT < 30 ms
v=pd.read_csv(C.VOT,keep_default_na=False); v=v[(v.context=="before vowel")&(v.note=="")]
F["Unaspirated voiceless stops (VOT < 30 ms, singleton onsets)"]=[int((pd.to_numeric(v.VOT_ms)<C.ASPIRATION_VOT_MS).sum()),len(v)]
res=[dict(feature=k,match=v_[0],of=v_[1],pct=round(100*v_[0]/v_[1],1)) for k,v_ in F.items() if isinstance(v_,list)]
pd.DataFrame(res).to_csv(C.TABLES/"inde_features.csv",index=False)
print(pd.DataFrame(res).to_string()); print("aspiration marks: IndE template",asp_ind,"mine",asp_me)
# TRAP/LOT/STRUT symbols in IndE template
from collections import Counter
for s in ("TRAP","LOT","THOUGHT","STRUT","BATH","NURSE","DRESS"):
    c=Counter()
    for w,li in zip(W,L):
        if "retake" in li.mark: continue
        no=int(li.mark.split()[0])
        if lex.get((no,w.mark))==s:
            ind=[strip(x) for x in ph("IndE (MFA)",w.minTime,w.maxTime) if isv(x)]
            c.update(ind[:3])
    print(s, c.most_common(4))
