"""Fig. 3 (revised): one denominator per panel. Update FT when the full-text set is expanded."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.5,"axes.spines.top":False,"axes.spines.right":False})
NAVY,TEAL,GREY,LIGHT="#1F3A5F","#2A9D8F","#B8C2CC","#E9EEF2"
MD_N=4228
MD=[("Sustainability language",12.0,"506"),("Green-metric term",1.4,"58"),
    ("Improvement language (rule)",72.7,"3,075"),("Explicit claim over batch (est.)",30.0,"precision-corrected")]
FT_N=134
FT=[("Sustainability language",48.5,"65"),("Green-metric term",6.0,"8"),
    ("Metric value, own process",2.2,"3"),("Abstract claims advantage over batch",23.9,"32")]
CELLS={"claim, value":1,"claim, no value":31,"value, no claim":2,"neither":100}
fig=plt.figure(figsize=(7.1,5.6)); gs=fig.add_gridspec(2,2,height_ratios=[1,1.05],width_ratios=[1.35,1],hspace=0.75,wspace=0.45)
def bars(ax,data,N,title,col,tag):
    labs=[d[0] for d in data][::-1]; vals=[d[1] for d in data][::-1]; ns=[d[2] for d in data][::-1]
    b=ax.barh(range(len(vals)),vals,color=col,height=0.6)
    if "est." in labs[0] or "est." in labs[-1]:
        for i,l in enumerate(labs):
            if "est." in l: b[i].set_hatch("////"); b[i].set_facecolor("white"); b[i].set_edgecolor(col)
    for i,(v,n) in enumerate(zip(vals,ns)): ax.text(v+1.2,i,f"{v:.1f}%  ({n})",va="center",fontsize=7.5)
    ax.set_yticks(range(len(vals))); ax.set_yticklabels(labs); ax.set_xlim(0,100); ax.set_xlabel(f"Share of records (%), N = {N:,}")
    ax.xaxis.grid(True,ls="--",color="#ddd"); ax.set_axisbelow(True)
    ax.set_title(title,loc="left",fontsize=9,fontweight="bold",color=NAVY)
    ax.text(-0.02,1.12,tag,transform=ax.transAxes,fontweight="bold",fontsize=11,ha="right")
ax=fig.add_subplot(gs[0,:]); bars(ax,MD,MD_N,f"Metadata: titles, abstracts and keywords (N = {MD_N:,})",NAVY,"(a)")
ax=fig.add_subplot(gs[1,0]); bars(ax,FT,FT_N,f"Full texts, reference lists excluded (N = {FT_N})",TEAL,"(b)")
ax=fig.add_subplot(gs[1,1]); ax.set_aspect("equal"); ax.axis("off")
order=[("claim, value","#C0392B"),("value, no claim","#E39B3B"),("claim, no value",TEAL),("neither",LIGHT)]
cols=[];[cols.extend([c]*CELLS[k]) for k,c in order]
W=14
for i,c in enumerate(cols):
    r,q=divmod(i,W); ax.add_patch(plt.Rectangle((q,-r),0.86,0.86,color=c,ec="#9AA5B1" if c==LIGHT else c,lw=0.3))
ax.set_xlim(-0.3,W+0.2); ax.set_ylim(-(len(cols)//W)-0.5,1.3)
ax.set_title(f"Same {FT_N} papers, hand-labelled",loc="left",fontsize=9,fontweight="bold",color=NAVY)
ax.text(-0.02,1.12,"(c)",transform=ax.transAxes,fontweight="bold",fontsize=11,ha="right")
labels={"claim, value":"Claims advantage and reports a value","value, no claim":"Reports a value, no claim","claim, no value":"Claims advantage, no value","neither":"Neither"}
hs=[plt.Rectangle((0,0),1,1,color=c,ec="#9AA5B1" if c==LIGHT else c) for k,c in order]
ax.legend(hs,[f"{labels[k]} ({CELLS[k]})" for k,_ in order],loc="upper center",bbox_to_anchor=(0.5,-0.02),frameon=False,fontsize=7,ncol=1)
fig.savefig("Fig3_revised.png",dpi=600,bbox_inches="tight"); fig.savefig("Fig3_revised.pdf",bbox_inches="tight")
