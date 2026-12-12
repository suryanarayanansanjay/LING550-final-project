"""Stage 18. The data workbook: every transcription and measurement behind the paper, with
summary formulas. -> results/SuryanarayananSanjay_FP_data.xlsx (run LibreOffice recalculation
afterwards to store formula values; see README)."""
from _common import C, frame_targets
T_=C.TABLES
import json, textgrid, numpy as np, pandas as pd, pyreadr
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment
n=json.load(open(C.NARROW)); d=pd.read_csv(C.MEASUREMENTS)
vt=pd.read_csv(T_/"vowel_tokens.csv").set_index("token_id")
GAp=[" ".join(p.mark for p in ph) for w,ph in frame_targets(C.ALIGN_GA)]; INp=[" ".join(p.mark for p in ph) for w,ph in frame_targets(C.ALIGN_INDE)]
F="Arial"; HF=PatternFill("solid",fgColor="2B4C7E"); HFont=Font(name=F,bold=True,color="FFFFFF",size=10)
N=Font(name=F,size=10); B=Font(name=F,size=10,bold=True); BL=Font(name=F,size=10,color="0000FF"); I=Font(name=F,size=9,italic=True,color="555555")
def header(ws,cols,widths,freeze="C2"):
    for j,(c,w) in enumerate(zip(cols,widths),1):
        x=ws.cell(1,j,c); x.font=HFont; x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical="center",horizontal="center")
        ws.column_dimensions[L(j)].width=w
    ws.freeze_panes=freeze; ws.row_dimensions[1].height=32
def put(ws,r,c,v,font=N,fmt=None):
    if isinstance(v,float) and v!=v: v=None
    x=ws.cell(r,c,v); x.font=font
    if fmt: x.number_format=fmt
    return x
wb=Workbook()
# ---------- README
ws=wb.active; ws.title="README"; ws.column_dimensions["A"].width=3; ws.column_dimensions["B"].width=110; ws.sheet_view.showGridLines=False
R=[("t","LING 450/550 Final Project: Data Workbook"),("s","Sanjay Suryanarayanan  |  Option 1: Analysis of my own speech  |  Comparison variety: General American English (GA)"),("",""),
("h","What this workbook contains"),
("p","All transcriptions and acoustic measurements behind my write-up. Every sheet is referenced in the paper by name."),
("b","Transcription: GA, Standard Indian English (IndE) and my narrow IPA transcription of all 300 target words (+2 retakes), with the acoustic evidence behind each transcription."),
("b","Vowel data: F1, F2, F3 at 20%, 50% and 80% of every stressed vowel, duration, glide, and Lobanov-normalized F1/F2."),
("b","Vowel summary: my mean for each lexical set beside GA means from Hillenbrand et al. (1995), in Hz and normalized."),
("b","Vowel contrasts: Pillai scores for vowel pairs in my speech and in GA."),
("b","Diphthongs: glide (formant movement from 20% to 80%) for FACE and GOAT compared with my true diphthongs and monophthongs."),
("b","Rhoticity data / F3 baseline / Rhoticity summary: lowest F3 in every postvocalic and prevocalic /r/ context, the no-/r/ baseline, and rates of r-colouring."),
("b","Transcription patterns: counts of each consonant and vowel pattern against GA expectations, plus voice onset time (VOT)."),
("",""),("h","How the data were produced"),
("b","Recording: 300 frame sentences \"I say ___ again\", read once in a quiet room with a laptop built-in microphone; mono WAV, 44.1 kHz, 16-bit."),
("b","Alignment: Montreal Forced Aligner 3.4.3 (english_mfa acoustic model), run with the GA dictionary, the IndE dictionary, and both combined."),
("b","Measurement: Praat (via Parselmouth), Burg LPC, 5 formants, 5000 Hz ceiling, 25 ms window, 5 ms step."),
("b","Vowels shorter than 40 ms (mostly FOOT words, where the aligner compressed the vowel) and the two retakes are excluded from summaries (Include = 0)."),
("",""),("h","Conventions"),
("b","Blue numbers are reference values from published sources (source in a cell comment or note). Black numbers are my measurements or formulas."),
("b","Lexical sets follow Wells (1982). F3 in the rhoticity sheets is the 10th percentile of F3 within the /r/ interval (robust minimum)."),
("",""),("h","Comparison with Standard Indian English (added)"),
("b","IndE template: my broad transcription vs the GA and Indian English dictionary forms for every word, with edit distances."),
("b","IndE features: how often my transcription follows each feature the Indian English template specifies."),
("b","Length contrasts, Onset r type, Retroflex F3, VOT comparison: acoustic tests of Indian English and Tamil English predictions."),
]
for i,(k,t) in enumerate(R,2):
    c=ws.cell(i,2,("•  "+t) if k=="b" else t); c.alignment=Alignment(wrap_text=True,vertical="top")
    c.font={"t":Font(name=F,size=16,bold=True,color="2B4C7E"),"s":Font(name=F,size=11,color="555555"),"h":Font(name=F,size=12,bold=True,color="2B4C7E")}.get(k,N)
    if len(t)>105: ws.row_dimensions[i].height=15*(len(t)//100+1)
# ---------- Transcription
ws=wb.create_sheet("Transcription")
header(ws,["List no.","Word","GA (MFA)","IndE (MFA)","IPA (my transcription)","Acoustic evidence","Note"],[8,14,22,22,24,46,9])
for i,r in d.iterrows():
    k=str(r.token_id)
    for j,v in enumerate([int(r.list_no),r.word,GAp[i],INp[i],n[k]["ipa"],n[k]["basis"],"retake" if r["take"]=="retake" else ""],1): put(ws,i+2,j,v)
put(ws,len(d)+3,1,"GA and IndE: phones from MFA aligned to my recording with each dictionary (MFA symbols). IPA: my narrow transcription; evidence: VOT for aspiration, F3 for r-colouring, glide for FACE/GOAT.",I)
# ---------- Vowel data
ws=wb.create_sheet("Vowel data")
cols=["List no.","Word","Lexical set","Vowel (IPA)","Duration (ms)","F1 20%","F2 20%","F1 50%","F2 50%","F3 50%","F1 80%","F2 80%","Glide (Hz)","F1 (z)","F2 (z)","Include","Note"]
header(ws,cols,[8,14,13,9,10,8,8,8,8,8,8,8,9,8,8,8,34])
for i,r in d.iterrows():
    k=str(r.token_id); row=i+2; ph=n[k]["phones"]; vs=[p[3].replace("ˈ","") for p in ph if abs(p[0]-r.v_start)<1e-3]
    inc=int(r["take"]!="retake" and r.v_dur_ms>=40); note="retake" if r["take"]=="retake" else ("vowel too short to measure (<40 ms)" if r.v_dur_ms<40 else "")
    z1=vt.loc[r.token_id,"zF1"] if r.token_id in vt.index else None; z2=vt.loc[r.token_id,"zF2"] if r.token_id in vt.index else None
    vals=[int(r.list_no),r.word,r.stressed_vowel_lexset,vs[0] if vs else r.vowel_phone,r.v_dur_ms,r.F1_20,r.F2_20,r.F1_50,r.F2_50,r.F3_50,r.F1_80,r.F2_80,
          f"=SQRT((K{row}-F{row})^2+(L{row}-G{row})^2)",None if z1 is None else round(float(z1),3),None if z2 is None else round(float(z2),3),inc,note]
    for j,v in enumerate(vals,1): put(ws,row,j,v,fmt="0" if j==13 else ("0.00" if j in(14,15) else None))
nV=len(d)+1
put(ws,nV+2,1,"z = Lobanov-normalized (my mean and SD across the 12 shared lexical-set means). Glide = distance in the F1/F2 plane from 20% to 80% of the vowel.",I)
# ---------- Vowel summary
XS={"i":"FLEECE","I":"KIT","e":"FACE","E":"DRESS","{":"TRAP","A":"LOT","O":"THOUGHT","o":"GOAT","U":"FOOT","u":"GOOSE","V":"STRUT","3'":"NURSE"}
h=pyreadr.read_r(str(C.H95))['h95']; h=h[h.type=="m"].copy(); h["set"]=h.vowel.map(XS)
for f in ("f1","f2"):
    g=h.groupby("speaker")[f]; h["z"+f]=(h[f]-g.transform("mean"))/g.transform("std")
GA=h.groupby("set").agg(F1=("f1","mean"),F2=("f2","mean"),F3=("f3","mean"),zF1=("zf1","mean"),zF2=("zf2","mean"),sd1=("zf1","std"),sd2=("zf2","std"))
ws=wb.create_sheet("Vowel summary")
cols=["Lexical set","n","F1 (me)","F2 (me)","F3 (me)","F1 (GA)","F2 (GA)","F3 (GA)","ΔF1 (Hz)","ΔF2 (Hz)","F1 z (me)","F2 z (me)","F1 z (GA)","F2 z (GA)","GA SD z F1","GA SD z F2","ΔF1 in GA SDs","ΔF2 in GA SDs","Outside GA range?"]
header(ws,cols,[12,5,8,8,8,8,8,8,8,8,8,8,8,8,8,8,10,10,10],freeze="B2")
SETS=["FLEECE","KIT","FACE","DRESS","TRAP","LOT","THOUGHT","GOAT","FOOT","GOOSE","STRUT","NURSE","BATH","PALM","START","NORTH/FORCE","NEAR","SQUARE","PRICE","MOUTH","CHOICE"]
VD="'Vowel data'!"; rg=lambda c:f"{VD}${c}$2:${c}${nV}"
for i,s in enumerate(SETS,2):
    crit=f'{rg("C")},$A{i},{rg("P")},1'; put(ws,i,1,s,B); put(ws,i,2,f"=COUNTIFS({crit})")
    for j,c in zip((3,4,5,11,12),("H","I","J","N","O")): put(ws,i,j,f'=IFERROR(AVERAGEIFS({rg(c)},{crit}),"")',fmt="0.00" if j>10 else "0")
    if s in GA.index:
        g=GA.loc[s]
        for j,v,fm in ((6,g.F1,"0"),(7,g.F2,"0"),(8,g.F3,"0"),(13,g.zF1,"0.00"),(14,g.zF2,"0.00"),(15,g.sd1,"0.00"),(16,g.sd2,"0.00")): put(ws,i,j,round(float(v),3),BL,fm)
        put(ws,i,9,f"=C{i}-F{i}",fmt="+0;-0;0"); put(ws,i,10,f"=D{i}-G{i}",fmt="+0;-0;0")
        put(ws,i,17,f"=(K{i}-M{i})/O{i}",fmt="+0.0;-0.0;0.0"); put(ws,i,18,f"=(L{i}-N{i})/P{i}",fmt="+0.0;-0.0;0.0")
        put(ws,i,19,f'=IF(OR(ABS(Q{i})>2,ABS(R{i})>2),"yes","no")')
e=len(SETS)+3
put(ws,e,1,"GA (blue): 45 adult men, Hillenbrand et al. (1995), /hVd/ words, steady-state formants (h95 data, R package phonTools). z values: Lobanov per speaker. 'Outside GA range' = my mean more than 2 GA between-speaker SDs from the GA mean on F1 or F2.",I)
# ---------- Vowel contrasts
P=pd.read_csv(T_/"pillai.csv")
ws=wb.create_sheet("Vowel contrasts")
header(ws,["Pair","n (first)","n (second)","Distance between means (Hz)","Pillai (me)","F (2, df)","df","p","Pillai (GA, 45 men)","Reading"],[16,9,9,13,10,9,6,10,12,40],freeze="B2")
read={"FLEECE-KIT":"distinct, but closer than GA; length carries more of the contrast","FACE-KIT":"heavily overlapping (GA: distinct)","DRESS-TRAP":"clearly distinct","TRAP-BATH":"distinct: BATH is a back [ɑː]","LOT-THOUGHT":"merged (no significant difference)","FOOT-GOOSE":"distinct (FOOT tokens few, n = 9)","STRUT-LOT":"overlapping (no significant difference)"}
for i,r in P.iterrows():
    vals=[r.pair,int(r.n_a),int(r.n_b),r.dist_Hz,r.pillai_me,r.F,int(r.df2),float(r.p),None if pd.isna(r.pillai_GA) else r.pillai_GA,read.get(r.pair,"")]
    for j,v in enumerate(vals,1): put(ws,i+2,j,v,BL if j==9 else N,{5:"0.00",6:"0.00",8:"0.0000",9:"0.00",4:"0"}.get(j))
put(ws,len(P)+3,1,"Pillai score from a one-way MANOVA on F1 and F2 (0 = complete overlap, 1 = complete separation; Hay, Warren & Drager, 2006; Nycz & Hall-Lew, 2013). GA computed on Lobanov-normalized Hillenbrand tokens.",I)
dr=json.load(open(T_/"results_vowels.json"))["duration_ratios"][0]
put(ws,len(P)+5,1,"Duration (ms)",B); put(ws,len(P)+6,1,"FLEECE / KIT (me)"); put(ws,len(P)+6,2,f'=AVERAGEIFS({rg("E")},{rg("C")},"FLEECE",{rg("P")},1)/AVERAGEIFS({rg("E")},{rg("C")},"KIT",{rg("P")},1)',fmt="0.00")
put(ws,len(P)+7,1,"FLEECE / KIT (GA)"); put(ws,len(P)+7,2,dr["GA"],BL,"0.00")
# ---------- Diphthongs
ws=wb.create_sheet("Diphthongs")
header(ws,["Lexical set","Type","n","Mean glide (Hz)","SD glide (Hz)","ΔF1 20→80% (Hz)","ΔF2 20→80% (Hz)","IPA (mine)"],[12,22,6,11,10,12,12,10],freeze="B2")
typ={"FACE":("FACE/GOAT","eː"),"GOAT":("FACE/GOAT","oː"),"PRICE":("true diphthong","aɪ"),"MOUTH":("true diphthong","aʊ"),"CHOICE":("true diphthong","ɔɪ"),"FLEECE":("monophthong","iː"),"GOOSE":("monophthong","uː / ʉː")}
for i,(s,(tp,ipa)) in enumerate(typ.items(),2):
    crit=f'{rg("C")},$A{i},{rg("P")},1'
    put(ws,i,1,s,B); put(ws,i,2,tp); put(ws,i,3,f"=COUNTIFS({crit})")
    put(ws,i,4,f"=AVERAGEIFS({rg('M')},{crit})",fmt="0")
    put(ws,i,6,f"=AVERAGEIFS({rg('K')},{crit})-AVERAGEIFS({rg('F')},{crit})",fmt="+0;-0;0"); put(ws,i,7,f"=AVERAGEIFS({rg('L')},{crit})-AVERAGEIFS({rg('G')},{crit})",fmt="+0;-0;0"); put(ws,i,8,ipa)
T=pd.read_csv(T_/"trajectories.csv",index_col=0)
for i,s in enumerate(typ,2): put(ws,i,5,float(T.loc[s,"len_sd"]),fmt="0")
tt=dr2=json.load(open(T_/"results_vowels.json"))["traj_test"]
put(ws,11,1,f"FACE+GOAT glide (mean {tt['mono_mean']} Hz) vs PRICE+MOUTH+CHOICE (mean {tt['diph_mean']} Hz): Welch t = {tt['t']}, p < .001. Threshold for transcribing [eː oː] vs [eɪ oʊ]: 423 Hz (midway between my monophthong and diphthong means).",I)
# ---------- Rhoticity data
rt=pd.read_csv(T_/"rhotic_tokens.csv"); S=json.load(open(T_/"results_rhotic.json"))
ws=wb.create_sheet("Rhoticity data")
header(ws,["List no.","Word","Context","Position","GA phones (MFA)","Start (s)","End (s)","F3 (Hz)","r-coloured?","IPA (mine)"],[8,14,22,14,20,9,9,8,10,22])
for i,r in rt.iterrows():
    row=i+2
    for j,v in enumerate([int(r.list_no),r.word,r.context,r.position,r.GA_phones,r.start,r.end,r.F3_low,f"=IF(H{row}<'Rhoticity summary'!$B$4,1,0)",n[str(int(r.token_id))]["ipa"]],1): put(ws,row,j,v)
nR=len(rt)+1
# ---------- F3 baseline
Bz=pd.read_csv(T_/"baseline_F3.csv")
ws=wb.create_sheet("F3 baseline")
header(ws,["Word","F3 (Hz), 10th pct in vowel","F3 (Hz) at midpoint"],[14,16,14],freeze="A2")
for i,r in Bz.iterrows():
    put(ws,i+2,1,r.word); put(ws,i+2,2,round(float(r.F3)) if r.F3==r.F3 else None); put(ws,i+2,3,r.F3_mid)
nB=len(Bz)+1
# ---------- Rhoticity summary
ws=wb.create_sheet("Rhoticity summary"); ws.column_dimensions["A"].width=34
for c,w in zip("BCDE",(12,12,12,12)): ws.column_dimensions[c].width=w
put(ws,1,1,"Reference values and criterion",B)
put(ws,2,1,"My F3 baseline (vowels in words without /r/)"); put(ws,2,2,f"=AVERAGE('F3 baseline'!B2:B{nB})",fmt="0")
put(ws,3,1,"GA [ɝ] F3, 45 men (Hillenbrand et al., 1995)"); put(ws,3,2,S["GA_er_F3"],BL)
put(ws,4,1,"r-colouring criterion (midpoint)"); put(ws,4,2,"=ROUND((B2+B3)/2,0)",B)
put(ws,5,1,"GA non-/r/ vowels F3, 45 men"); put(ws,5,2,S["GA_nonr_F3"],BL)
put(ws,6,1,"SD of my baseline"); put(ws,6,2,f"=STDEV('F3 baseline'!B2:B{nB})",fmt="0")
put(ws,8,1,"By context",B); 
for j,hd in enumerate(["n","Mean F3 (Hz)","r-coloured","% r-coloured"],2): put(ws,8,j,hd,B)
RD="'Rhoticity data'!"; rr=lambda c:f"{RD}${c}$2:${c}${nR}"
ctxs=["NURSE (stressed ɝ)","vowel + coda r","lettER (unstressed ɚ)","prevocalic r (control)"]
for i,cx in enumerate(ctxs,9):
    put(ws,i,1,cx); put(ws,i,2,f'=COUNTIFS({rr("C")},A{i})'); put(ws,i,3,f'=AVERAGEIFS({rr("H")},{rr("C")},A{i})',fmt="0")
    put(ws,i,4,f'=SUMIFS({rr("I")},{rr("C")},A{i})'); put(ws,i,5,f"=D{i}/B{i}",fmt="0.0%")
put(ws,13,1,"All postvocalic /r/ (excl. control)",B); put(ws,13,2,"=SUM(B9:B11)"); put(ws,13,3,f'=AVERAGEIFS({rr("H")},{rr("C")},"<>prevocalic r (control)")',fmt="0"); put(ws,13,4,"=SUM(D9:D11)"); put(ws,13,5,"=D13/B13",fmt="0.0%")
put(ws,15,1,"By position (postvocalic only)",B)
for i,pos in enumerate(["word-final","pre-consonantal"],16):
    put(ws,i,1,pos); put(ws,i,2,f'=COUNTIFS({rr("D")},A{i})'); put(ws,i,3,f'=AVERAGEIFS({rr("H")},{rr("D")},A{i})',fmt="0"); put(ws,i,4,f'=SUMIFS({rr("I")},{rr("D")},A{i})'); put(ws,i,5,f"=D{i}/B{i}",fmt="0.0%")
put(ws,19,1,"Sensitivity: % postvocalic tokens with F3 < 2000 Hz"); put(ws,19,5,f'=COUNTIFS({rr("H")},"<2000",{rr("C")},"<>prevocalic r (control)")/B13',fmt="0.0%")
put(ws,21,1,"Published comparison rates (postvocalic /r/ realised)",B)
put(ws,22,1,"Tamil-L1 Indian English (Wiltshire & Harnsberger, 2006)"); put(ws,22,5,0.15,BL,"0%")
put(ws,23,1,"Delhi Indian English (Chand, 2010): approximant or trill"); put(ws,23,5,0.624,BL,"0.0%")
put(ws,24,1,"General American"); put(ws,24,5,"rhotic (Ladefoged, 1999)",BL)
# ---------- Transcription patterns
PT=pd.read_csv(T_/"transcription_patterns.csv"); VS=pd.read_csv(T_/"vot_summary.csv")
ws=wb.create_sheet("Transcription patterns")
header(ws,["Pattern (my speech vs GA expectation)","Count","Out of","%"],[46,8,8,8],freeze="A2")
order=["stop onsets aspirated (VOT ≥ 30 ms)","GA flap /t d/ → not flapped","/t d/ → retroflex [ʈ ɖ]","/θ ð/ → dental stop [t̪ d̪]","/w/ → [ʋ]","/v/ → [ʋ]","GA dark [ɫ] → clear [l]","FACE/GOAT → monophthong [eː oː]","vowel nasalised before coda nasal","unstressed vowels reduced (me)","unstressed vowels reduced (GA dictionary)","word-final tap [ɾ] (before 'again')"]
PTi=PT.set_index("pattern")
for i,p in enumerate(order,2):
    r=PTi.loc[p]; put(ws,i,1,p); put(ws,i,2,int(r["count"]))
    if r["of"]>0: put(ws,i,3,int(r["of"])); put(ws,i,4,f"=B{i}/C{i}",fmt="0%")
put(ws,15,1,"Glottalization: curtain [ˈkʰɜːʈə̃n] and mountain [ˈmãʊnʈʲɪ̃n] have a released [ʈ] and a vowel before [n] (GA typically [ʔn̩]); no [ʔ] anywhere.",I)
put(ws,17,1,"Voice onset time, word-initial voiceless stops before a vowel",B); put(ws,17,2,"n",B); put(ws,17,3,"Mean (ms)",B); put(ws,17,4,"GA (ms)",B)
ga_vot={"p":58,"t":70,"k":80}
for i,(_,r) in enumerate(VS.set_index("place").loc[["p","t","k"]].reset_index().iterrows(),18):
    put(ws,i,1,f"/{r.place}/"+(" (incl. retroflex [ʈ])" if r.place=="t" else "")); put(ws,i,2,int(r["count"])); put(ws,i,3,int(r["mean"])); put(ws,i,4,ga_vot[r.place],BL)
put(ws,21,1,"GA VOT: Lisker & Abramson (1964), isolated words.",I)


# ================= Comparison with Standard Indian English =================
# ---------- IndE template
TD=pd.read_csv(T_/"inde_template_distance.csv"); TR=json.load(open(T_/"results_template.json"))
ws=wb.create_sheet("IndE template")
header(ws,["List no.","Word","Mine (broad)","GA form","IndE form","Distance to GA","Distance to IndE","Closer to","Phones (mine)"],[8,14,22,22,22,10,10,10,9])
for i,r in TD.iterrows():
    row=i+2
    for j,v in enumerate([int(r.list_no),r.word,r.me,r.GA,r.IndE,int(r.d_GA),int(r.d_IndE),f'=IF(G{row}<F{row},"IndE",IF(F{row}<G{row},"GA","tie"))',int(r.n)],1): put(ws,row,j,v)
e=len(TD)+1; s0=e+2
put(ws,s0,1,"Summary",B)
for k,(lab,f,fm_) in enumerate([("Closer to IndE",f'=COUNTIF(H2:H{e},"IndE")',None),("Closer to GA",f'=COUNTIF(H2:H{e},"GA")',None),("Equidistant",f'=COUNTIF(H2:H{e},"tie")',None),
        ("Exact match to IndE",f"=COUNTIF(G2:G{e},0)",None),("Exact match to GA",f"=COUNTIF(F2:F{e},0)",None),
        ("Per-phone distance to IndE",f"=SUM(G2:G{e})/SUM(I2:I{e})","0.0%"),("Per-phone distance to GA",f"=SUM(F2:F{e})/SUM(I2:I{e})","0.0%")],s0+1):
    put(ws,k,2,lab); put(ws,k,3,f,fmt=fm_)
put(ws,s0+9,1,"Distance = Levenshtein distance between broad phone strings (stress, length, aspiration and secondary articulations removed). IndE form = MFA Indian English dictionary pronunciation aligned to my recording. Wilcoxon signed-rank GA vs IndE distance: "+("p < .001." if TR["wilcoxon_p"]<.001 else f"p = {TR['wilcoxon_p']:.3f}."),I)
# ---------- IndE features
FE=pd.read_csv(T_/"inde_features.csv").set_index("feature")
LAB={"IndE monophthong [eː oː] → mine monophthong":"Monophthongal FACE, GOAT [eː oː]","IndE clear [l] → mine clear [l]":"Clear [l]",
     "IndE dental [t̪ d̪] → mine dental":"Dental stops [t̪ d̪] for /θ ð/","IndE [ʋ] → mine [ʋ]":"[ʋ] for /w v/",
     "IndE retroflex [ʈ ɖ] → mine retroflex":"Retroflex [ʈ ɖ] for /t d/","Unaspirated voiceless stops (VOT < 30 ms, singleton onsets)":"Unaspirated voiceless stops (VOT < 30 ms, singleton onsets)"}
ws=wb.create_sheet("IndE features")
header(ws,["Feature specified by the IndE template","Matching words","Eligible words","%"],[44,12,12,8],freeze="A2")
for i,(k,lab) in enumerate(LAB.items(),2):
    put(ws,i,1,lab); put(ws,i,2,int(FE.loc[k,"match"])); put(ws,i,3,int(FE.loc[k,"of"])); put(ws,i,4,f"=B{i}/C{i}",fmt="0%")
# ---------- Length contrasts
LC=pd.read_csv(T_/"length_contrasts.csv")
ws=wb.create_sheet("Length contrasts")
header(ws,["Pair (long / short)","n long","n short","Mean long (ms)","Mean short (ms)","Ratio","Welch t","p"],[20,8,8,12,12,8,9,10],freeze="A2")
for i,r in LC.iterrows():
    row=i+2
    for j,v in enumerate([f"{r.a} / {r.b}",int(r.n_a),int(r.n_b),int(r.mean_a),int(r.mean_b),f"=D{row}/E{row}",float(r.t),float(r.p)],1): put(ws,row,j,v,fmt={6:"0.00",8:"0.0000"}.get(j))
put(ws,len(LC)+3,1,"From the Vowel data sheet (Include = 1). FOOT values are unreliable (compressed boundaries).",I)
# ---------- Onset r type
OR=pd.read_csv(T_/"onset_r_type.csv")
ws=wb.create_sheet("Onset r type")
header(ws,["List no.","Word","Context","Start (s)","End (s)","Intensity dip (dB)","Dip width (ms)","F3 (Hz)","Type"],[8,14,24,9,9,10,10,8,13])
for i,r in OR.iterrows():
    for j,v in enumerate([int(r.list_no),r.word,r.context,r.start,r.end,r.depth_dB,int(r.dip_ms),None if r.F3!=r.F3 else int(r.F3),r.type],1): put(ws,i+2,j,v)
e=len(OR)+1; c0=e+2
put(ws,c0,1,"Counts",B)
for j,t_ in enumerate(["approximant","tap","weak/vocalic"],3): put(ws,c0,j,t_,B)
for k,cx in enumerate(["intervocalic onset /r/","cluster onset /r/ (after C)"],c0+1):
    put(ws,k,2,cx)
    for j,t_ in enumerate(["approximant","tap","weak/vocalic"],3): put(ws,k,j,f'=COUNTIFS(C2:C{e},B{k},I2:I{e},"{t_}")')
put(ws,c0+4,1,f"Approximant: F3 (10th percentile) below {S['threshold']} Hz. Tap: otherwise, an intensity dip of at least {C.TAP_DIP_DB} dB lasting no more than {C.TAP_MAX_MS} ms. Otherwise weak/vocalic. Exploratory classification.",I)
# ---------- Retroflex F3
RF=pd.read_csv(T_/"retroflex_F3.csv"); RR=json.load(open(T_/"results_retroflex.json"))
ws=wb.create_sheet("Retroflex F3")
header(ws,["List no.","Word","Vowel","Following stop","Place","Vowel (ms)","F3 midpoint (Hz)","F3 offset (Hz)","ΔF3 (Hz)"],[8,14,8,10,10,9,11,11,9])
for i,r in RF.iterrows():
    row=i+2
    for j,v in enumerate([int(r.list_no),r.word,r.vowel,r.stop,r.place,int(r.vowel_ms),int(r.F3_mid),int(r.F3_offset),f"=H{row}-G{row}"],1): put(ws,row,j,v)
e=len(RF)+1; put(ws,e+2,1,"Mean ΔF3",B)
for k,pl in enumerate(["retroflex","alveolar"],e+3):
    put(ws,k,2,pl); put(ws,k,3,f"=AVERAGEIF(E2:E{e},B{k},I2:I{e})",fmt="0"); put(ws,k,4,f"=COUNTIF(E2:E{e},B{k})")
pt=f"p = {RR['welch_p']:.3f}".replace("0.",".")
put(ws,e+6,1,f"Offset = median F3 in the last 5–25 ms of the vowel before the closure. Welch t (retroflex vs alveolar) = {RR['welch_t']:.2f}, {pt}.".replace("= -","= −"),I)
# ---------- VOT comparison
V=pd.read_csv(C.VOT,keep_default_na=False); V=V[(V.context=="before vowel")&(V.note=="")]
ws=wb.create_sheet("VOT comparison")
header(ws,["List no.","Word","Stop","Place","VOT (ms)","Aspirated (≥30 ms)"],[8,14,8,8,9,12])
PL={"p":"p","t":"t","ʈ":"t","k":"k","c":"k"}
for i,(_,r) in enumerate(V.iterrows(),2):
    for j,v in enumerate([int(r.list_no),r.word,r.stop,PL[r.stop[0]],int(r.VOT_ms),f"=IF(E{i}>={C.ASPIRATION_VOT_MS},1,0)"],1): put(ws,i,j,v)
e=len(V)+1; h0=e+2
for j,hd in enumerate(["Place","Mine (ms)","n","GA (ms)"],1): put(ws,h0,j,hd,B)
for k,pl in enumerate(["p","t","k"],h0+1):
    put(ws,k,1,pl); put(ws,k,2,f"=AVERAGEIF(D2:D{e},A{k},E2:E{e})",fmt="0"); put(ws,k,3,f"=COUNTIF(D2:D{e},A{k})"); put(ws,k,4,ga_vot[pl],BL)
put(ws,h0+4,1,"Share aspirated"); put(ws,h0+4,2,f"=AVERAGE(F2:F{e})",fmt="0%")
put(ws,h0+5,1,"GA: Lisker & Abramson (1964). Tamil English place means range 38–74 ms (Wiltshire & Harnsberger, 2006). The IndE template marks no aspiration.",I)
wb.save(C.WORKBOOK_OUT); print("saved", C.WORKBOOK_OUT)
