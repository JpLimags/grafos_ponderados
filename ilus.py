import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
BASE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(BASE+"/fig",exist_ok=True)
NAVY="#14126B"; ROY="#3A34D8"; ORG="#E4572E"; GR="#D9D9E3"; INK="#0B0B1F"; MUT="#6B6B85"
V="ABCDE"
E={("A","B"):4,("A","C"):2,("B","C"):1,("C","D"):8,("C","E"):10,("D","E"):2}  # sem B-D, inserida na fig. 1
def W(u,v,edges): return edges.get((u,v)) or edges.get((v,u)) or 0
def lists(edges,order=None):
    L={v:[] for v in V}
    for (u,v),w in edges.items(): L[u].append((v,w)); L[v].append((u,w))
    return L
def base():
    fig,ax=plt.subplots(figsize=(16,5)); ax.set_xlim(0,16); ax.set_ylim(-0.2,5); ax.axis("off"); return fig,ax
def box(ax,x,y,w,h,fc,ec="none",lw=0): ax.add_patch(Rectangle((x,y),w,h,fc=fc,ec=ec,lw=lw))
def txt(ax,x,y,s,**k):
    k.setdefault("ha","center"); k.setdefault("va","center"); k.setdefault("color",INK); k.setdefault("fontsize",20); ax.text(x,y,s,**k)
X0=1.0; CW=0.8
def matrix(ax,edges,hi_cells=(),hi_row=None,scan=None):
    txt(ax,X0+2.0,4.75,"Matriz de adjacência",fontsize=21,fontweight="bold",color=NAVY)
    for j,c in enumerate(V): txt(ax,X0+j*CW+CW/2,4.25,c,fontsize=18,color=MUT)
    for i,r in enumerate(V):
        y=4.0-(i+1)*CW; txt(ax,X0-0.35,y+CW/2,r,fontsize=18,color=MUT)
        for j,c in enumerate(V):
            w=W(r,c,edges); fc=GR
            if hi_row==r: fc="#C9CCFF"
            if (r,c) in hi_cells: fc=ORG
            elif scan and hi_row==r and w: fc=ROY
            box(ax,X0+j*CW,y,CW,CW,fc,"white",2)
            col="white" if fc in (ORG,ROY) else (INK if w else MUT)
            txt(ax,X0+j*CW+CW/2,y+CW/2,str(w) if w else "0",color=col,fontweight="bold" if w else "normal")
LX=8.7
def lst(ax,L,hi_row=None,new=(),checked=()):
    txt(ax,LX+3.0,4.75,"Lista de adjacência",fontsize=21,fontweight="bold",color=NAVY)
    for i,r in enumerate(V):
        y=4.0-(i+1)*CW
        box(ax,LX,y,CW,CW-0.08,NAVY if hi_row!=r else ROY); txt(ax,LX+CW/2,y+(CW-0.08)/2,r,color="white",fontweight="bold")
        for k,(v,w) in enumerate(L[r]):
            x=LX+1.2+k*1.5; fc=GR
            if (r,v) in new: fc=ORG
            elif (r,v) in checked: fc="#C9CCFF"
            elif hi_row==r: fc=ROY
            col="white" if fc in (ORG,ROY) else INK
            box(ax,x,y,1.3,CW-0.08,fc); txt(ax,x+0.65,y+(CW-0.08)/2,f"({v},{w})",color=col,fontsize=19)
            ax.add_patch(FancyArrowPatch((x-0.12,y+(CW-0.08)/2),(x,y+(CW-0.08)/2),arrowstyle="-|>",mutation_scale=12,color=MUT,lw=1.5)) if k>0 else None
        if L[r]:
            ax.add_patch(FancyArrowPatch((LX+CW,y+(CW-0.08)/2),(LX+1.2,y+(CW-0.08)/2),arrowstyle="-|>",mutation_scale=12,color=MUT,lw=1.5))
def save(fig,n): fig.savefig(f"{BASE}/fig/{n}.png",dpi=150,facecolor="white"); plt.close(fig)

# 1. inserir B-D (peso 5)
E1=dict(E); E1[("B","D")]=5
fig,ax=base(); matrix(ax,E1,hi_cells={("B","D"),("D","B")}); L=lists(E1); lst(ax,L,new={("B","D"),("D","B")})
txt(ax,X0+4.3,2.8,"2 escritas",fontsize=17,color=ORG,fontweight="bold",ha="left")
txt(ax,14.4,2.8,"2 anexações",fontsize=17,color=ORG,fontweight="bold",ha="left")
save(fig,"ilus_inserir")
# 2. consultar A-D (nao existe)
fig,ax=base(); matrix(ax,E,hi_cells={("A","D")}); L=lists(E); lst(ax,L,hi_row="A",checked={("A","B"),("A","C")})
box(ax,X0+3*CW,4.0-CW,CW,CW,ORG,"white",2); txt(ax,X0+3*CW+CW/2,4.0-CW/2,"0",color="white",fontweight="bold")
txt(ax,X0+4.3,3.6,"1 acesso",fontsize=17,color=ORG,fontweight="bold",ha="left")
txt(ax,LX+1.2+3.1,3.6,"2 comparações, sem D",fontsize=17,color=ORG,fontweight="bold",ha="left")
save(fig,"ilus_consultar")
# 3. vizinhos de C
fig,ax=base(); matrix(ax,E,hi_row="C",scan=True); L=lists(E); lst(ax,L,hi_row="C")
txt(ax,X0+4.3,2.0,"varre as\nV = 5 células",fontsize=17,color=ROY,fontweight="bold",ha="left")
txt(ax,14.3,1.99,"4 leituras",fontsize=17,color=ROY,fontweight="bold",ha="left")
save(fig,"ilus_vizinhos")
