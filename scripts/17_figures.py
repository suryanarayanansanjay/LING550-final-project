"""Stage 17. All eight figures of the paper (PDF and PNG) -> results/figures/."""
from _common import C, formant_object
T_=C.TABLES
import json, logging, numpy as np, pandas as pd, pyreadr, parselmouth, matplotlib
logging.getLogger("fontTools").setLevel(logging.ERROR)
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fmg
from matplotlib.patches import Ellipse
for f in ["Regular","Bold","Italic","BoldItalic"]: fmg.fontManager.addfont(str(C.FONTS/f"CharisSIL-{f}.ttf"))
plt.rcParams.update({"font.family":"Charis SIL","font.size":8.5,"axes.edgecolor":"#9a9993","axes.linewidth":0.8,"xtick.color":"#55544f","ytick.color":"#55544f","axes.labelcolor":"#2b2b2a","pdf.fonttype":42})
B,O,A,GR,INK,MUT="#2a78d6","#eb6834","#1baf7a","#8a8984","#2b2b2a","#6b6a65"
FIG=str(C.FIGURES)+"/"
def style(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.grid(color="#ecebe7",lw=0.6); ax.set_axisbelow(True)
def save(fig,name): fig.savefig(FIG+name+".pdf",bbox_inches="tight"); fig.savefig(FIG+name+".png",dpi=200,bbox_inches="tight"); plt.close(fig)
def ell(ax,X,col,nsd=1.0,**kw):
    if len(X)<3: return
    c=np.cov(X.T); w,v=np.linalg.eigh(c); ang=np.degrees(np.arctan2(v[1,1],v[0,1]))
    ax.add_patch(Ellipse(X.mean(0),2*nsd*np.sqrt(w[1]),2*nsd*np.sqrt(w[0]),angle=ang,fill=False,ec=col,lw=1.2,**kw))
SETS12=["FLEECE","KIT","FACE","DRESS","TRAP","LOT","THOUGHT","GOAT","FOOT","GOOSE","STRUT","NURSE"]
XS={"i":"FLEECE","I":"KIT","e":"FACE","E":"DRESS","{":"TRAP","A":"LOT","O":"THOUGHT","o":"GOAT","U":"FOOT","u":"GOOSE","V":"STRUT","3'":"NURSE"}
t=pd.read_csv(T_/"vowel_tokens.csv"); u=t[t.include==1]
h=pyreadr.read_r(str(C.H95))['h95']; h=h[h.type=="m"].copy(); h["set"]=h.vowel.map(XS)
for f in ("f1","f2"):
    g=h.groupby("speaker")[f]; h["z"+f]=(h[f]-g.transform("mean"))/g.transform("std")
# ---- Fig 1 normalized vowel space
fig,ax=plt.subplots(figsize=(4.4,3.6))
uu=u[u.stressed_vowel_lexset.isin(SETS12)]
ax.scatter(uu.zF2,uu.zF1,s=7,color=B,alpha=0.22,lw=0)
for s in SETS12:
    G=h[h.set==s][["zf2","zf1"]].values; ell(ax,G,O,1.0,ls=(0,(3,2)),alpha=0.8)
    gm=G.mean(0); mm=uu[uu.stressed_vowel_lexset==s][["zF2","zF1"]].mean().values
    ax.plot([gm[0],mm[0]],[gm[1],mm[1]],color=GR,lw=0.8,zorder=2)
    ax.scatter(*gm,s=42,facecolor="white",edgecolor=O,lw=1.6,zorder=3)
    ax.scatter(*mm,s=42,color=B,edgecolor="white",lw=1,zorder=4)
    off={"LOT":(-24,-12),"THOUGHT":(6,2),"FLEECE":(-6,8),"FACE":(-28,4),"KIT":(5,4)}.get(s,(5,4))
    ax.annotate(s,mm,xytext=off,textcoords="offset points",fontsize=7,color=INK)
ax.scatter([],[],s=42,color=B,label="My mean"); ax.scatter([],[],s=7,color=B,alpha=0.4,label="My tokens")
ax.scatter([],[],s=42,facecolor="white",edgecolor=O,lw=1.6,label="GA mean (Hillenbrand et al., 1995)")
ax.plot([],[],color=O,ls=(0,(3,2)),label="GA ±1 SD across 45 men")
ax.invert_xaxis(); ax.invert_yaxis(); style(ax)
ax.set_xlabel("Normalized F2 (Lobanov z)"); ax.set_ylabel("Normalized F1 (Lobanov z)")
ax.legend(frameon=False,fontsize=6.8,loc="lower left"); save(fig,"fig1_vowel_space_normalized")
# ---- Fig 2 contrasts small multiples
P=pd.read_csv(T_/"pillai.csv").set_index("pair")
pairs=[("FLEECE","KIT"),("FACE","KIT"),("DRESS","TRAP"),("TRAP","BATH"),("LOT","THOUGHT"),("STRUT","LOT")]
fig,axs=plt.subplots(2,3,figsize=(5.7,3.6),sharex=True,sharey=True)
for ax,(a,b) in zip(axs.flat,pairs):
    for s,c in ((a,B),(b,O)):
        X=u[u.stressed_vowel_lexset==s][["F2_50","F1_50"]].values
        ax.scatter(X[:,0],X[:,1],s=10,color=c,alpha=0.7,lw=0,label=s); ell(ax,X,c,1.0)
    r=P.loc[f"{a}-{b}"]; ga="" if pd.isna(r.pillai_GA) else f", GA {r.pillai_GA:.2f}"
    ax.set_title(f"{a} vs {b}\nPillai: me {r.pillai_me:.2f}{ga}",fontsize=7.5,color=INK)
    ax.legend(frameon=False,fontsize=6.5,loc="lower left",handletextpad=0.1); style(ax)
axs[0,0].invert_xaxis(); axs[0,0].invert_yaxis()
for ax in axs[1]: ax.set_xlabel("F2 (Hz)")
for ax in axs[:,0]: ax.set_ylabel("F1 (Hz)")
fig.tight_layout(); save(fig,"fig2_vowel_contrasts")
# ---- Fig 3 trajectories
fig,ax=plt.subplots(figsize=(4.2,3.3))
cols={"FACE":B,"GOAT":B,"PRICE":O,"MOUTH":O,"CHOICE":O,"FLEECE":GR,"GOOSE":GR}
T=pd.read_csv(T_/"trajectories.csv",index_col=0)
for s,c in cols.items():
    r=T.loc[s]; ax.annotate("",xy=(r.F2_80,r.F1_80),xytext=(r.F2_20,r.F1_20),arrowprops=dict(arrowstyle="-|>",color=c,lw=1.8,mutation_scale=12))
    ax.scatter(r.F2_20,r.F1_20,s=14,color=c,zorder=3)
    off={"PRICE":(-30,-14),"MOUTH":(6,-12),"GOOSE":(5,6),"CHOICE":(5,-11),"GOAT":(5,-11),"FACE":(5,-11),"FLEECE":(5,-11)}[s]
    ax.annotate(f"{s} ({int(r.len_mean)} Hz)",(r.F2_20,r.F1_20),xytext=off,textcoords="offset points",fontsize=7,color=INK)
ax.plot([],[],color=B,lw=1.8,label="FACE, GOAT"); ax.plot([],[],color=O,lw=1.8,label="True diphthongs (PRICE, MOUTH, CHOICE)"); ax.plot([],[],color=GR,lw=1.8,label="Monophthongs (FLEECE, GOOSE)")
ax.set_xlim(2250,850); ax.set_ylim(680,280); style(ax)
ax.set_xlabel("F2 (Hz)"); ax.set_ylabel("F1 (Hz)"); ax.legend(frameon=False,fontsize=6.8,loc="upper center",bbox_to_anchor=(0.5,-0.17),ncol=2)
save(fig,"fig3_trajectories")
# ---- Fig 4 rhoticity
rt=pd.read_csv(T_/"rhotic_tokens.csv"); S=json.load(open(T_/"results_rhotic.json"))
import textgrid
d=pd.read_csv(C.MEASUREMENTS)
snd=parselmouth.Sound(str(C.WAV)); fm=formant_object(snd)
groups=[("Vowels in words\nwithout /r/",None),("NURSE\n(GA [ɝ])","NURSE (stressed ɝ)"),("Vowel + coda /r/\n(GA [ɑɹ], [ɔɹ]…)","vowel + coda r"),("lettER\n(GA [ɚ])","lettER (unstressed ɚ)"),("Prevocalic /r/\n(control)","prevocalic r (control)")]
B0=pd.read_csv(T_/"baseline_F3.csv").F3.dropna().values
fig,ax=plt.subplots(figsize=(4.7,3.2)); rng=np.random.default_rng(1)
for i,(lab,ctx) in enumerate(groups):
    v=B0 if ctx is None else rt[rt.context==ctx].F3_low.dropna().values
    ax.boxplot(v,positions=[i],widths=0.5,showfliers=False,medianprops=dict(color=INK),boxprops=dict(color=GR),whiskerprops=dict(color=GR),capprops=dict(color=GR))
    ax.scatter(i+rng.uniform(-0.16,0.16,len(v)),v,s=8,color=GR if ctx is None else B,alpha=0.55,lw=0,zorder=3)
    ax.text(i,1480,f"n = {len(v)}",ha="center",fontsize=7,color=MUT)
ax.axhline(S["threshold"],color=INK,ls=(0,(4,3)),lw=0.9,label=f"r-colouring criterion ({S['threshold']} Hz)")
ax.axhline(S["GA_er_F3"],color=O,ls=(0,(1,2)),lw=1.3,label=f"GA [ɝ] mean, 45 men ({S['GA_er_F3']} Hz)")
ax.legend(frameon=False,fontsize=6.8,loc="upper right")
ax.set_xticks(range(len(groups))); ax.set_xticklabels([g[0] for g in groups],fontsize=6.8)
ax.set_ylim(1450,2750); ax.set_ylabel("F3 (Hz), 10th percentile in interval"); style(ax)
save(fig,"fig4_rhoticity_F3")
# ---- Fig 5 spectrograms
def panel(ax,word,label):
    r=d[(d.word==word)&(d["take"]!="retake")].iloc[0]; a,b=r.word_start-0.03,r.word_end+0.03
    part=snd.extract_part(a,b,parselmouth.WindowShape.RECTANGULAR,1,True)
    sp=part.to_spectrogram(window_length=0.005,maximum_frequency=5000); X,Y=sp.x_grid(),sp.y_grid()
    S_=10*np.log10(np.maximum(sp.values,1e-12)); vmax=S_.max()
    ax.pcolormesh(X,Y,S_,vmin=vmax-60,vmax=vmax,cmap="Greys",shading="auto")
    ts=np.arange(r.v_start,r.word_end-0.01,0.005)
    for fn,c in ((1,"#3987e5"),(2,"#3987e5"),(3,O)):
        ys=[fm.get_value_at_time(fn,x) for x in ts]; ax.plot(ts,ys,".",ms=2.6,color=c)
    ax.set_xlim(a,b); ax.set_ylim(0,5000); ax.set_title(label,fontsize=8,color=INK); ax.set_xlabel("Time (s)")
    for s in ("top","right"): ax.spines[s].set_visible(False)
fig,axs=plt.subplots(1,2,figsize=(5.7,2.6),sharey=True)
rr=rt.set_index("word")
panel(axs[0],"herb",f"herb [hɜːb]: F3 stays high ({int(rr.loc['herb','F3_low'])} Hz)")
panel(axs[1],"flower",f"flower [ˈflaʊəɾ]: F3 dips ({int(rr.loc['flower','F3_low'])} Hz)")
axs[0].set_ylabel("Frequency (Hz)")
axs[1].plot([],[],".",color=O,label="F3"); axs[1].plot([],[],".",color="#3987e5",label="F1, F2"); axs[1].legend(frameon=False,fontsize=7.5,loc="upper right",markerscale=3)
fig.tight_layout(); save(fig,"fig5_spectrograms")


# ---- Fig 6 IndE template agreement, Fig 8 onset /r/ type and retroflex F3
def style_x(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.grid(color="#ecebe7",lw=0.6,axis="x"); ax.set_axisbelow(True)

F_=pd.read_csv(T_/"inde_features.csv").set_index("feature")
LAB={"IndE monophthong [eː oː] → mine monophthong":"Monophthongal FACE, GOAT [eː oː]","IndE clear [l] → mine clear [l]":"Clear [l]",
     "IndE dental [t̪ d̪] → mine dental":"Dental stops [t̪ d̪] for /θ ð/","IndE [ʋ] → mine [ʋ]":"[ʋ] for /w v/",
     "IndE retroflex [ʈ ɖ] → mine retroflex":"Retroflex [ʈ ɖ] for /t d/","Unaspirated voiceless stops (VOT < 30 ms, singleton onsets)":"Unaspirated voiceless stops"}
feat=[(lab,int(F_.loc[k,"match"]),int(F_.loc[k,"of"])) for k,lab in LAB.items()]
fig,ax=plt.subplots(figsize=(5.2,2.5))
y=np.arange(len(feat))[::-1]
for yi,(lab,a,b) in zip(y,feat):
    p=100*a/b; col=B if p>=85 else (O if p<50 else "#f2a33a")
    ax.barh(yi,p,height=0.55,color=col); ax.text(p+1.5,yi,f"{p:.0f}%  ({a}/{b})",va="center",fontsize=7.5,color=INK)
ax.set_yticks(y); ax.set_yticklabels([f[0] for f in feat],fontsize=7.8); ax.set_xlim(0,118); ax.set_xticks([0,25,50,75,100])
ax.set_xlabel("% of eligible words matching the IndE template"); style_x(ax)
fig.tight_layout(); save(fig,"fig6_inde_template_agreement")
# Fig 8: rhotic type + retroflex dF3
rt=pd.read_csv(T_/"onset_r_type.csv"); rf=pd.read_csv(T_/"retroflex_F3.csv")
fig,axs=plt.subplots(1,2,figsize=(5.9,2.7),gridspec_kw=dict(width_ratios=[1.05,1]))
ax=axs[0]; ctxs=["intervocalic onset /r/","cluster onset /r/ (after C)"]
labs=["Between vowels\n(verify, borrow)","After a consonant\n(grocery, prayer)"]
cols={"approximant":B,"tap":O,"weak/vocalic":"#c8c7c1"}
bottom=np.zeros(len(ctxs))
for typ in ["approximant","tap","weak/vocalic"]:
    vals=np.array([100*((rt.context==c)&(rt.type==typ)).sum()/(rt.context==c).sum() for c in ctxs])
    ax.bar(range(len(ctxs)),vals,bottom=bottom,color=cols[typ],width=0.62,label=typ.replace("weak/vocalic","weak / vocalic"),edgecolor="white",lw=1)
    for i,(v,b0) in enumerate(zip(vals,bottom)):
        if v>=9: ax.text(i,b0+v/2,f"{v:.0f}",ha="center",va="center",fontsize=7,color="white" if typ!="weak/vocalic" else INK)
    bottom+=vals
for i,c in enumerate(ctxs): ax.text(i,102,f"n = {(rt.context==c).sum()}",ha="center",fontsize=6.8,color=MUT)
ax.set_xticks(range(len(ctxs))); ax.set_xticklabels(labs,fontsize=6.8); ax.set_ylim(0,110); ax.set_ylabel("% of /r/ tokens")
ax.set_title("(a) Type of onset /r/",fontsize=8,color=INK); ax.set_xlim(-0.6,1.6); ax.legend(frameon=False,fontsize=6.6,loc="upper center",bbox_to_anchor=(0.5,-0.25),ncol=3)
for s in ("top","right"): ax.spines[s].set_visible(False)
ax=axs[1]; rng=np.random.default_rng(2)
for i,(pl,c) in enumerate((("alveolar",GR),("retroflex",B))):
    v=rf[rf.place==pl].dF3.values
    ax.boxplot(v,positions=[i],widths=0.5,showfliers=False,medianprops=dict(color=INK),boxprops=dict(color=GR),whiskerprops=dict(color=GR),capprops=dict(color=GR))
    ax.scatter(i+rng.uniform(-0.15,0.15,len(v)),v,s=8,color=c,alpha=0.6,lw=0,zorder=3)
    ax.text(i,-560,f"n = {len(v)}",ha="center",fontsize=6.8,color=MUT)
ax.axhline(0,color=INK,lw=0.6,ls=(0,(3,2)))
ax.set_xticks([0,1]); ax.set_xticklabels(["Before [t d]","Before [ʈ ɖ]"],fontsize=7.5); ax.set_ylabel("F3 change into closure (Hz)"); ax.set_ylim(-600,600)
ax.set_title("(b) F3 at vowel offset",fontsize=8,color=INK)
for s in ("top","right"): ax.spines[s].set_visible(False)
fig.tight_layout(); save(fig,"fig8_rhotic_type_retroflex")

# ---- Fig 7 tap vs approximant
I=snd.to_intensity(minimum_pitch=100,time_step=0.002)
d=pd.read_csv(T_/"onset_r_type.csv")
def panel(ax,word,title):
    r=d[(d.word==word)].iloc[0]; a,b=r.start-0.12,r.end+0.14
    part=snd.extract_part(a,b,parselmouth.WindowShape.RECTANGULAR,1,True)
    sp=part.to_spectrogram(window_length=0.005,maximum_frequency=5000); S=10*np.log10(np.maximum(sp.values,1e-12)); vm=S.max()
    ax.pcolormesh(sp.x_grid(),sp.y_grid(),S,vmin=vm-60,vmax=vm,cmap="Greys",shading="auto")
    ts=np.arange(a+0.01,b-0.01,0.005)
    for fn,c in ((2,"#3987e5"),(3,O)): ax.plot(ts,[fm.get_value_at_time(fn,t) for t in ts],".",ms=2.4,color=c)
    ax.axvspan(r.start,r.end,color="#f2c94c",alpha=0.25,lw=0)
    ax2=ax.twinx(); ti=np.arange(a,b,0.002); ax2.plot(ti,[I.get_value(t) for t in ti],color=INK,lw=0.9); ax2.set_ylim(20,90); ax2.set_yticks([]) 
    ax.set_xlim(a,b); ax.set_ylim(0,5000); ax.set_title(title,fontsize=8,color=INK); ax.set_xlabel("Time (s)")
    for s in ("top",): ax.spines[s].set_visible(False)
fig,axs=plt.subplots(1,2,figsize=(5.7,2.6),sharey=True)
rv=d[d.word=="verify"].iloc[0]; rb=d[d.word=="borrow"].iloc[0]
panel(axs[0],"verify",f"verify: tap-like dip ({rv.depth_dB:.0f} dB, {rv.dip_ms} ms), F3 {rv.F3} Hz")
panel(axs[1],"borrow",f"borrow: no dip, F3 lowered to {rb.F3} Hz")
axs[0].set_ylabel("Frequency (Hz)")
axs[1].plot([],[],".",color=O,label="F3"); axs[1].plot([],[],".",color="#3987e5",label="F2"); axs[1].plot([],[],color=INK,lw=0.9,label="Intensity")
axs[1].legend(frameon=False,fontsize=6.8,loc="upper right",markerscale=3)
fig.tight_layout(); save(fig,"fig7_tap_vs_approximant")

print('figures written to', C.FIGURES)
