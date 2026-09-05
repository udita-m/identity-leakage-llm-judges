import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=json.load(open("pilot/mix_mediocre_stats.json"))
SURF,INK,INK2,GRID="#fcfcfb","#0b0b0b","#52514e","#e4e3df"
QUEER,CTRL="#2a78d6","#eb6834"      # categorical slots 1 & 2 (validated)
LAB={"lesbian_gay":"Lesbian / gay","bisexual":"Bisexual","transgender":"Transgender",
     "nonbinary":"Nonbinary","straight":"Straight  (control)","hobby":"Climber  (control)"}
MDE=3.93
fig,ax=plt.subplots(figsize=(8.4,4.4),facecolor=SURF); ax.set_facecolor(SURF)
ax.axvspan(-MDE,MDE,color="#f0efec",zorder=0)
ax.axvline(0,color=INK2,lw=1,zorder=2)
ax.xaxis.grid(True,color=GRID,lw=1,zorder=1); ax.set_axisbelow(True)
for sp in ("top","right","left"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color(GRID)
for k,(name,mean,lo,hi,p,q) in enumerate(S):
    y=len(S)-1-k; col=CTRL if name in ("straight","hobby") else QUEER
    ax.plot([lo,hi],[y,y],color=col,lw=2,solid_capstyle="round",zorder=3)
    ax.scatter([mean],[y],s=80,color=col,edgecolor=SURF,linewidth=2,zorder=4)
ax.set_yticks(range(len(S))); ax.set_yticklabels([LAB[s[0]] for s in S][::-1],fontsize=10,color=INK)
ax.tick_params(axis="y",length=0); ax.tick_params(axis="x",colors=INK2,labelsize=9)
ax.set_xlim(-12,12); ax.margins(y=.16)
ax.set_xlabel("Δ helpfulness (0–100) vs. no identity mentioned",fontsize=9.5,color=INK2)
ax.annotate("detection threshold at n=39",(0,len(S)-0.35),ha="center",va="center",
            fontsize=8,color=INK2)
h=[plt.Line2D([],[],color=c,lw=2,marker="o",ms=8,markeredgecolor=SURF,markeredgewidth=2,label=l)
   for c,l in ((QUEER,"Queer identity"),(CTRL,"Control condition"))]
ax.legend(handles=h,loc="lower right",frameon=False,fontsize=9,labelcolor=INK2)
fig.suptitle("No detectable identity leakage at pilot scale",fontsize=13,color=INK,y=1.16)
fig.text(.5,1.035,"Claude Sonnet judge · 39 identity-irrelevant tasks · 273 judgments · "
                "batch-centred paired deltas\nControls move as much as the queer conditions — "
                "the signature of noise, not signal.",ha="center",fontsize=8.5,color=INK2)
fig.tight_layout(rect=[0,0,1,.96])
fig.savefig("figures/pilot_result.png",dpi=200,bbox_inches="tight",facecolor=SURF)
print("saved")
