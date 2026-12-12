"""Stage 11. Counts of consonant and vowel patterns in my transcription against GA
expectations, and VOT of word-initial voiceless stops."""
from _common import C, frame_targets
import json, re, numpy as np, pandas as pd, textgrid, unicodedata
OUT=str(C.TABLES)+"/"
n=json.load(open(C.NARROW)); d=pd.read_csv(C.MEASUREMENTS); d=d[d["take"]!="retake"].copy()
tg_all=frame_targets(C.ALIGN_GA)
dfull=pd.read_csv(C.MEASUREMENTS)
GAp={int(r.token_id):ph for (_,r),(w,ph) in zip(dfull.iterrows(),tg_all)}
usd={}
for l in open(C.DICT_US_ONLY,encoding="utf8"):
    w,p=l.rstrip("\n").split("\t"); usd.setdefault(w,[]).append(p.split())
V0="iɪeɛæaɑɒɔoʊuʉəɐʌɚɝɜ"
strip=lambda s:"".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c)).replace("ˈ","").replace("ː","").replace("˞","")
isv=lambda s:len(strip(s))>0 and strip(s)[0] in V0
P={}; rows=[]
cnt=lambda k:P.setdefault(k,[0,0])
for _,r in d.iterrows():
    k=str(r.token_id); ph=n[k]["phones"]; my=[p[3] for p in ph]; myb=[strip(x) for x in my]; ga=usd[r.word][0]; ipa=n[k]["ipa"]
    # w / v
    if "w" in ga: c=cnt("/w/ → [ʋ]"); c[1]+=1; c[0]+= "ʋ" in myb
    if any(x.startswith("v") for x in ga): c=cnt("/v/ → [ʋ]"); c[1]+=1; c[0]+= "ʋ" in myb
    if any(x in("θ","ð") for x in ga): c=cnt("/θ ð/ → dental stop [t̪ d̪]"); c[1]+=1; c[0]+= any(("t̪" in x) or ("d̪" in x) for x in my)
    if any(re.match(r"^[td](ʰ|ʲ)?$",x) for x in ga) or any(x=="ɾ" for x in ga):
        c=cnt("/t d/ → retroflex [ʈ ɖ]"); c[1]+=1; c[0]+= any(x[:1] in("ʈ","ɖ") for x in myb)
    if any(x=="ɫ" for x in ga): c=cnt("GA dark [ɫ] → clear [l]"); c[1]+=1; c[0]+= ("l" in myb and "ɫ" not in myb)
    if r.stressed_vowel_lexset in("FACE","GOAT"):
        c=cnt("FACE/GOAT → monophthong [eː oː]"); c[1]+=1; v=strip(my[[i for i,p in enumerate(ph) if abs(p[0]-r.v_start)<1e-3][0]])
        c[0]+= v in("e","o")
    # flapping: GA dictionary has a flap variant
    if any(("ɾ" in ph) for v in usd.get(r.word,[]) for ph in v): c=cnt("GA flap /t d/ → not flapped"); c[1]+=1; c[0]+= any(x[:1] in("ʈ","ɖ","t","d") for x in myb)
    # nasalization
    if any(x in("m","n","ŋ","ɲ","ɳ") for x in myb): c=cnt("vowel nasalised before coda nasal"); c[1]+=1; c[0]+="̃" in ipa
    # word-final tap
    if myb and myb[-1]=="ɾ": cnt("word-final tap [ɾ] (before 'again')")[0]+=1
    if "ʔ" in ipa: cnt("glottal stop [ʔ]")[0]+=1
    # vowel reduction (unstressed vowels, polysyllables)
    vs=[i for i,x in enumerate(my) if isv(x)]
    if len(vs)>1:
        si=[i for i in vs if abs(ph[i][0]-r.v_start)<1e-3]
        for i in vs:
            if si and i==si[0]: continue
            c=cnt("unstressed vowels reduced (me)"); c[1]+=1; c[0]+= strip(my[i]) in("ə","ɪ","ʊ","ɚ")
        gph=GAp[int(r.token_id)]; gv=[i for i,p in enumerate(gph) if isv(p.mark)]
        if len(gv)>1:
            ov=[max(0,min(r.v_end,gph[i].maxTime)-max(r.v_start,gph[i].minTime)) for i in gv]; gs=gv[int(np.argmax(ov))]
            for i in gv:
                if i==gs: continue
                c=cnt("unstressed vowels reduced (GA dictionary)"); c[1]+=1; c[0]+= strip(gph[i].mark) in("ə","ɪ","ʊ","ɚ")
    # aspiration from basis
    b=n[k]["basis"]
    for m in re.findall(r"VOT (\d+) ms: (aspirated|unaspirated|devoiced \S+)",b):
        cnt("stop onsets aspirated (VOT ≥ 30 ms)")[1]+=1; cnt("stop onsets aspirated (VOT ≥ 30 ms)")[0]+= m[1]!="unaspirated"
for k,(a,b) in P.items(): rows.append(dict(pattern=k,count=int(a),of=int(b),pct=round(100*a/b,1) if b else None))
pt=pd.DataFrame(rows); pt.to_csv(OUT+"transcription_patterns.csv",index=False); print(pt.to_string())
for w in ["curtain","mountain"]:
    r=d[d.word==w].iloc[0]; print(w, n[str(r.token_id)]["ipa"], [p.mark for p in GAp[int(r.token_id)]], usd.get(w))
v=pd.read_csv(C.VOT,keep_default_na=False); v["VOT_ms"]=pd.to_numeric(v.VOT_ms,errors="coerce")
s=v[(v.context=="before vowel")&(v.note=="")]
s=s.assign(place=s.stop.str[0].map({"p":"p","t":"t","ʈ":"t","k":"k","c":"k"}))
vs=s.groupby("place").VOT_ms.agg(["count","mean"]).round(0); print(vs); vs.to_csv(OUT+"vot_summary.csv")
