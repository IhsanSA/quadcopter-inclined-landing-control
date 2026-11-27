"""Regenerate the three vector figures from the numerical study."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Arc, Circle
from matplotlib.colors import ListedColormap

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Liberation Sans","DejaVu Sans"],
    "font.size":8,"axes.titlesize":8.2,"axes.labelsize":8,"xtick.labelsize":7.3,
    "ytick.labelsize":7.3,"mathtext.fontset":"stixsans","axes.linewidth":.65,
    "xtick.major.width":.65,"ytick.major.width":.65,"pdf.fonttype":42,"savefig.facecolor":"white",
    "axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False})

def geometry():
    fig,ax=plt.subplots(figsize=(3.42,1.64))
    ax.set_xlim(-73,73);ax.set_ylim(-23,42);ax.set_aspect("equal");ax.axis("off")
    slope=np.deg2rad(15.)
    A,rf,d,hub=35.35,27.5,17.,10.
    z=d+A*np.tan(slope)
    x=np.array([-73,73])
    ax.fill_between(x,-30,x*np.tan(slope),color="#edeae4")
    ax.plot(x,x*np.tan(slope),color="#585c58",lw=1.15)
    ax.plot([-A,A],[z,z],color="#374c58",lw=1.7)
    ax.add_patch(Rectangle((-13,z-6),26,12,fc="#d7e3e6",ec="#344852",lw=.9))
    for xx in [-A,A]:
        ax.plot([xx,xx],[z-d,z+hub],color="#344852",lw=1.45)
        ax.plot([xx-rf,xx+rf],[z+hub]*2,color="#075e66",lw=1.8)
        ax.add_patch(Circle((xx,z-d),1.1,facecolor="#242e32",zorder=4))
    ax.plot(0,z,"+",ms=5,color="#273548")
    ax.plot(0,0,".",ms=3,color="#38434d")
    ax.plot([-14,17],[0,0],ls="--",lw=.67,color="#6c7778")
    ax.add_patch(Arc((0,0),19,19,theta1=0,theta2=15,color="#4d615e",lw=.8))
    ax.text(13.,1.8,r"$\alpha$",ha="center",va="center",fontsize=8)
    def arrow(xcoord,base,top,label,offset):
        ax.annotate("",xy=(xcoord,top),xytext=(xcoord,base),
                    arrowprops=dict(arrowstyle="<->",lw=.78,color="#3c5665",shrinkA=0,shrinkB=0,mutation_scale=6))
        ax.text(xcoord+offset,(top+base)/2,label,ha="right" if offset<0 else "left",va="center",fontsize=8)
    # The rotor axes are vertical for this level attitude. Arrows are translated
    # sideways for label clearance. Short guide marks identify the endpoints.
    for xx,dx,label in [(-A,-6,r"$h_{\rm down}$"),(A,-7,r"$h_{\rm up}$")]:
        xxplot=xx+dx
        ax.plot([xx,xxplot],[xx*np.tan(slope)]*2,ls=":",lw=.6,color="#56666e")
        arrow(xxplot,xx*np.tan(slope),z+hub,label,-1.5)
    tx=A+rf
    rim=np.array([tx,z+hub])
    n=np.array([-np.sin(slope),np.cos(slope)])
    near=rim-n*(n@rim)
    ax.annotate("",xy=rim,xytext=near,arrowprops=dict(arrowstyle="<->",color="#9c4e26",lw=.95,
                                                         mutation_scale=6,shrinkA=0,shrinkB=0))
    ax.text(61.5,24.,r"$g$",ha="center",color="#844322",fontsize=8.6)
    ax.annotate("first foot contact",xy=(A,z-d),xytext=(14,-14.3),ha="left",va="center",
                arrowprops=dict(arrowstyle="-",color="#3c4348",lw=.7),fontsize=7.4)
    fig.subplots_adjust(left=.01,right=.99,bottom=.02,top=.98)
    fig.savefig(OUT/"geometry.pdf")
    plt.close(fig)

def operating_map():
    grid=pd.read_csv(ROOT/"figure-data"/"grid.csv")
    angles=sorted(grid.slope.unique())
    heights=sorted(grid.h_D.unique())
    fills=["#e9ebed","#efd6b9","#b4ced0","#216a70"]
    fig,axes=plt.subplots(2,3,figsize=(7.00,3.52),sharex=True,sharey=True)
    methods=["PID-0","PID-C","PID-R","LQI-0","LQI-C","LQI-R"]
    for pos,(ax,method) in enumerate(zip(axes.flat,methods)):
        data=grid[grid.method==method].set_index(["h_D","slope"])
        states=np.empty((len(heights),len(angles)),int)
        for i,h in enumerate(heights):
            for j,a in enumerate(angles):
                row=data.loc[h,a]
                n,p=int(row.eligible),int(row.passes)
                s=0 if n==0 else (1 if p==0 else (3 if n==p else 2))
                states[i,j]=s
                fg="white" if s==3 else "#26343b"
                ax.text(j,i,f"{p}/{n}" if n else "–",ha="center",va="center",color=fg,fontsize=7.2)
                if row.both_headings:
                    ax.add_patch(Polygon([[j+.49,i+.49],[j+.22,i+.49],[j+.49,i+.22]],closed=True,
                                         facecolor="#121c21",edgecolor="white",linewidth=.25))
        ax.imshow(states,origin="lower",cmap=ListedColormap(fills),vmin=-.5,vmax=3.5,
                  interpolation="none",aspect="auto")
        ax.set_title(method,loc="left",fontweight="bold",pad=2.1)
        ax.set_xticks(range(len(angles)),[str(x) for x in angles])
        ax.set_yticks(range(len(heights)),[f"{h:g}" for h in heights])
        ax.set_xticks(np.arange(-.5,len(angles),1),minor=True)
        ax.set_yticks(np.arange(-.5,len(heights),1),minor=True)
        ax.grid(which="minor",color="white",linewidth=.55)
        ax.tick_params(which="both",length=0,pad=2)
        for spine in ax.spines.values():
            spine.set_visible(False)
        if pos%3==0:
            ax.set_ylabel(r"$h_0/D$",labelpad=2)
        if pos>=3:
            ax.set_xlabel(r"Slope $\alpha$ (deg)",labelpad=1)
    fig.subplots_adjust(left=.068,right=.993,bottom=.102,top=.943,hspace=.27,wspace=.17)
    fig.savefig(OUT/"operating-map.pdf")
    plt.close(fig)

def approach():
    df=pd.read_csv(ROOT/"figure-data"/"approach.csv")
    fig,axes=plt.subplots(2,1,figsize=(3.43,2.55),sharex=True)
    for ax,key,lab in zip(axes,["tilt_deg","foot_clearance_mm"],["Tilt (deg)","Lowest foot gap (mm)"]):
        for m,color,ls in [("LQI-C","#5a6270","--"),("LQI-R","#076a6c","-")]:
            g=df[df.method==m]
            ax.plot(g.time_from_descent_s,g[key],color=color,ls=ls,lw=1.35,label=m)
            ax.scatter(g.time_from_descent_s.iloc[-1],g[key].iloc[-1],s=19,facecolor="white",edgecolor=color,
                       linewidth=.95,zorder=5)
        ax.axvline(0,color="#9a9a9a",lw=.7,ls=":")
        ax.grid(axis="y",color="#dadcdd",lw=.5)
        ax.set_ylabel(lab)
        ax.tick_params(length=2.5,pad=2)
    axes[0].set_yticks([0,.5,1.])
    axes[0].set_ylim(-.07,1.18)
    axes[0].legend(loc="upper right",fontsize=7.5,ncols=2,handlelength=1.9,columnspacing=1.,
                   borderpad=0,labelspacing=.15)
    axes[1].set_yticks([0,20,40]);axes[1].set_ylim(-3,49)
    axes[1].set_xlabel("Time from descent command (s)")
    axes[1].set_xlim(-.67,4.51);axes[1].set_xticks([0,1,2,3,4])
    fig.subplots_adjust(left=.161,right=.98,top=.971,bottom=.174,hspace=.17)
    fig.savefig(OUT/"approach.pdf")
    plt.close(fig)

if __name__=="__main__":
    geometry()
    operating_map()
    approach()
