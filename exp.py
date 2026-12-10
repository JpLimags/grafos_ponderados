import os
BASE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE, "fig"), exist_ok=True)
import random, time, tracemalloc, json
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

random.seed(42)
NAVY="#1F3A5F"; TEAL="#2A9D8F"; ORANGE="#E76F51"; GRAY="#6B7280"
plt.rcParams.update({"font.size":13,"axes.spines.top":False,"axes.spines.right":False})

class MatrizAdj:
    def __init__(s,n,pond): s.n=n; s.pond=pond; s.M=[[0]*n for _ in range(n)]
    def add(s,u,v,w=1): s.M[u][v]=w; s.M[v][u]=w
    def has(s,u,v): return s.M[u][v]!=0
    def nbrs(s,u): return [v for v,x in enumerate(s.M[u]) if x!=0]
class ListaAdj:
    def __init__(s,n,pond): s.n=n; s.pond=pond; s.L=[[] for _ in range(n)]
    def add(s,u,v,w=1):
        if s.pond: s.L[u].append((v,w)); s.L[v].append((u,w))
        else: s.L[u].append(v); s.L[v].append(u)
    def has(s,u,v):
        return any(x[0]==v for x in s.L[u]) if s.pond else v in s.L[u]
    def nbrs(s,u): return [x[0] for x in s.L[u]] if s.pond else list(s.L[u])

def gen_edges(n,dens):
    m=int(dens*n*(n-1)/2); S=set()
    while len(S)<m:
        u,v=random.randrange(n),random.randrange(n)
        if u!=v: S.add((min(u,v),max(u,v)))
    return [(u,v,random.randint(1,20)) for u,v in S]

def build(cls,n,pond,edges):
    g=cls(n,pond)
    for u,v,w in edges: g.add(u,v,w if pond else 1)
    return g

N=1000
dens=[0.001,0.005,0.01,0.05,0.1,0.3]
res=[]
for d in dens:
    E=gen_edges(N,d)
    row={"d":d,"m":len(E)}
    for cls,name in [(MatrizAdj,"mat"),(ListaAdj,"lis")]:
        for pond in (False,True):
            tag=f"{name}_{'p' if pond else 'u'}"
            tracemalloc.start(); g=build(cls,N,pond,E); cur,_=tracemalloc.get_traced_memory(); tracemalloc.stop()
            row["mem_"+tag]=cur/1e6
            if pond:
                g2=cls(N,pond); t=time.perf_counter()
                for u,v,w in E: g2.add(u,v,w)
                row["ins_"+name]=(time.perf_counter()-t)/len(E)*1e6
                qs=[(random.randrange(N),random.randrange(N)) for _ in range(5000)]
                t=time.perf_counter()
                for u,v in qs: g.has(u,v)
                row["qry_"+name]=(time.perf_counter()-t)/len(qs)*1e6
                t=time.perf_counter()
                for u in range(N): g.nbrs(u)
                row["enu_"+name]=(time.perf_counter()-t)/N*1e6
    res.append(row); print(row)
json.dump(res,open(os.path.join(BASE,"res.json"),"w"),indent=1)

x=[r["d"]*100 for r in res]
def line(keys,labels,cols,title,yl,fn,logy=False):
    fig,ax=plt.subplots(figsize=(8,4.6))
    for k,l,c in zip(keys,labels,cols): ax.plot(x,[r[k] for r in res],"o-",label=l,color=c,lw=2.5)
    ax.set_xscale("log"); 
    if logy: ax.set_yscale("log")
    ax.set_xlabel("Densidade (% das arestas possíveis, V = 1000)"); ax.set_ylabel(yl); ax.set_title(title,loc="left",fontweight="bold")
    ax.legend(frameon=False); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(os.path.join(BASE,"fig",fn+".png"),dpi=200); plt.close(fig)
line(["mem_mat_u","mem_mat_p","mem_lis_u","mem_lis_p"],["Matriz (não pond.)","Matriz (pond.)","Lista (não pond.)","Lista (pond.)"],[NAVY,"#5B7DB1",ORANGE,TEAL],"Memória em função da densidade","Memória (MB)","mem")
line(["ins_mat","ins_lis"],["Matriz","Lista"],[NAVY,ORANGE],"Inserção de aresta (grafo ponderado)","µs por aresta","ins")
line(["qry_mat","qry_lis"],["Matriz","Lista"],[NAVY,ORANGE],"Consulta de adjacência (u, v)","µs por consulta","qry",logy=True)
line(["enu_mat","enu_lis"],["Matriz","Lista"],[NAVY,ORANGE],"Enumeração de vizinhos de um vértice","µs por vértice","enu",logy=True)

# figura 1: mesmo grafo, não ponderado x ponderado
G=nx.Graph(); ed=[("A","B",4),("A","C",2),("B","C",1),("B","D",5),("C","D",8),("C","E",10),("D","E",2)]
G.add_weighted_edges_from(ed); pos={"A":(0,1),"B":(1.2,1.6),"C":(1.2,0.4),"D":(2.6,1.6),"E":(2.6,0.4)}
fig,axs=plt.subplots(1,2,figsize=(11,4.4))
for ax,pond in zip(axs,(False,True)):
    nx.draw_networkx_nodes(G,pos,ax=ax,node_color=NAVY,node_size=1100)
    nx.draw_networkx_labels(G,pos,ax=ax,font_color="white",font_size=15,font_weight="bold")
    nx.draw_networkx_edges(G,pos,ax=ax,width=2.5,edge_color=GRAY)
    if pond: nx.draw_networkx_edge_labels(G,pos,edge_labels={(u,v):w for u,v,w in ed},ax=ax,font_size=14,font_color=ORANGE,font_weight="bold",bbox=dict(fc="white",ec="none",pad=1))
    ax.set_title("Ponderado" if pond else "Não ponderado",fontsize=16,fontweight="bold"); ax.axis("off"); ax.margins(.15)
fig.tight_layout(); fig.savefig(os.path.join(BASE,"fig","grafo.png"),dpi=200); plt.close(fig)

# figura 2: matriz e lista do grafo ponderado
idx={c:i for i,c in enumerate("ABCDE")}; M=np.zeros((5,5))
for u,v,w in ed: M[idx[u],idx[v]]=w; M[idx[v],idx[u]]=w
fig,ax=plt.subplots(figsize=(5,4.4))
ax.imshow(M>0,cmap="Blues",vmin=0,vmax=2)
for i in range(5):
    for j in range(5): ax.text(j,i,int(M[i,j]) if M[i,j] else "0",ha="center",va="center",fontsize=15,color="white" if M[i,j] else GRAY,fontweight="bold")
ax.set_xticks(range(5),list("ABCDE")); ax.set_yticks(range(5),list("ABCDE")); ax.xaxis.tick_top()
for s in ax.spines.values(): s.set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(BASE,"fig","matriz.png"),dpi=200); plt.close(fig)

# figura 3: esparso x denso com NetworkX
fig,axs=plt.subplots(1,2,figsize=(11,4.4))
for ax,(p,t) in zip(axs,[(0.06,"Esparso (densidade ≈ 6%)"),(0.7,"Denso (densidade ≈ 70%)")]):
    H=nx.gnp_random_graph(20,p,seed=3); pos=nx.circular_layout(H)
    nx.draw_networkx_nodes(H,pos,ax=ax,node_color=TEAL,node_size=260); nx.draw_networkx_edges(H,pos,ax=ax,alpha=.5,edge_color=GRAY)
    ax.set_title(f"{t}\n{H.number_of_edges()} arestas, V = 20",fontsize=14,fontweight="bold"); ax.axis("off")
fig.tight_layout(); fig.savefig(os.path.join(BASE,"fig","densidade.png"),dpi=200); plt.close(fig)

# ============================================================
# Parte visual: o que acontece "por dentro" das duas estruturas
# (grafo + matriz + lista, passo a passo) e BFS x Dijkstra
# ============================================================
from matplotlib.patches import Rectangle
from matplotlib.animation import PillowWriter, FuncAnimation
LIGHT="#E8EAF6"; HL="#FFD6C9"; HL2="#BFEBE5"
VERT="ABCDE"; IDX={c:i for i,c in enumerate(VERT)}
EDGES=[("A","B",4),("A","C",2),("B","C",1),("B","D",5),("C","D",8),("C","E",10),("D","E",2)]
POS={"A":(0,1),"B":(1.2,1.6),"C":(1.2,0.4),"D":(2.6,1.6),"E":(2.6,0.4)}

def estado(n):
    M=[[0]*5 for _ in range(5)]; L={c:[] for c in VERT}
    for u,v,w in EDGES[:n]:
        M[IDX[u]][IDX[v]]=M[IDX[v]][IDX[u]]=w; L[u].append((v,w)); L[v].append((u,w))
    return M,L

def desenhar(n, modo, titulo):
    M,L=estado(n)
    fig=plt.figure(figsize=(15,5.6)); fig.suptitle(titulo,fontsize=17,fontweight="bold",x=0.02,ha="left")
    ax1=fig.add_axes([0.01,0.05,0.28,0.80]); ax2=fig.add_axes([0.32,0.05,0.28,0.80]); ax3=fig.add_axes([0.63,0.05,0.36,0.80])
    # grafo
    G=nx.Graph(); G.add_nodes_from(VERT); G.add_weighted_edges_from(EDGES[:n])
    cores={}
    if modo=="ins" and n>0: cores[(EDGES[n-1][0],EDGES[n-1][1])]=ORANGE
    if modo=="qry": cores[("C","E")]=ORANGE
    if modo=="nbr": cores={(u,v):TEAL for u,v,_ in EDGES if "C" in (u,v)}
    ec=[cores.get(e,cores.get((e[1],e[0]),GRAY)) for e in G.edges()]
    ew=[5 if (e in cores or (e[1],e[0]) in cores) else 2 for e in G.edges()]
    nx.draw_networkx_nodes(G,POS,ax=ax1,node_color=NAVY,node_size=900); nx.draw_networkx_labels(G,POS,ax=ax1,font_color="white",font_size=14,font_weight="bold")
    nx.draw_networkx_edges(G,POS,ax=ax1,edge_color=ec,width=ew)
    nx.draw_networkx_edge_labels(G,POS,edge_labels={(u,v):w for u,v,w in EDGES[:n]},ax=ax1,font_size=12,bbox=dict(fc="white",ec="none",pad=1))
    ax1.set_title("Grafo",fontsize=14); ax1.axis("off"); ax1.margins(.15)
    # matriz
    ax2.set_xlim(-0.8,5); ax2.set_ylim(5,-0.9); ax2.axis("off"); ax2.set_title("Matriz de adjacência (V × V)",fontsize=14)
    for i in range(5):
        ax2.text(i+.5,-0.35,VERT[i],ha="center",va="center",fontweight="bold",fontsize=13); ax2.text(-0.4,i+.5,VERT[i],ha="center",va="center",fontweight="bold",fontsize=13)
        for j in range(5):
            cor=LIGHT
            if modo=="ins" and n>0:
                u,v,_=EDGES[n-1]
                if (i,j) in [(IDX[u],IDX[v]),(IDX[v],IDX[u])]: cor=HL
            if modo=="qry" and (i,j)==(IDX["C"],IDX["E"]): cor=HL
            if modo=="nbr" and i==IDX["C"]: cor=HL2
            ax2.add_patch(Rectangle((j,i),1,1,fc=cor,ec="#9CA3AF",lw=1.2))
            ax2.text(j+.5,i+.5,M[i][j],ha="center",va="center",fontsize=14,color=NAVY if M[i][j] else "#9CA3AF",fontweight="bold" if M[i][j] else "normal")
    # lista
    ax3.set_xlim(-0.6,9.6); ax3.set_ylim(5,-0.9); ax3.axis("off"); ax3.set_title("Lista de adjacência (só o que existe)",fontsize=14)
    for i,c in enumerate(VERT):
        ax3.text(-0.4,i+.5,c,ha="center",va="center",fontweight="bold",fontsize=13); ax3.text(0.25,i+.5,"→",ha="center",va="center",fontsize=14,color=GRAY)
        for k,(v,w) in enumerate(L[c]):
            cor=LIGHT
            if modo=="ins" and n>0:
                u,x,_=EDGES[n-1]
                if (c==u and v==x and k==len(L[c])-1) or (c==x and v==u and k==len(L[c])-1): cor=HL
            if modo in ("qry","nbr") and c=="C": cor=HL if modo=="qry" else HL2
            ax3.add_patch(Rectangle((0.6+k*2.2,i+.1),2.0,.8,fc=cor,ec="#9CA3AF",lw=1.2))
            ax3.text(1.6+k*2.2,i+.5,f"({v}, {w})",ha="center",va="center",fontsize=13,color=NAVY,fontweight="bold")
    return fig

def sub(fig,texto):
    fig.text(0.02,0.0,texto,fontsize=14,color=ORANGE,fontweight="bold",va="bottom")

def gerar_visuais():
    quadros=[]
    for n in range(1,8):
        u,v,w=EDGES[n-1]
        quadros.append((n,"ins",f"Inserir aresta {u}–{v} (peso {w})",
            "Matriz: escreve 2 células, O(1).   Lista: acrescenta 1 item em cada lista, O(1)."))
    quadros.append((7,"qry","Consultar: existe a aresta C–E?",
        "Matriz: lê 1 célula, O(1).   Lista: percorre a lista de C até achar E (4 itens), O(grau)."))
    quadros.append((7,"nbr","Enumerar os vizinhos de C",
        "Matriz: varre a linha inteira, V = 5 células, O(V).   Lista: lê só os 4 vizinhos, O(grau)."))
    caminhos=[]
    for i,(n,modo,t,s) in enumerate(quadros):
        fig=desenhar(n,modo,t); sub(fig,s); p=os.path.join(BASE,"fig",f"passo{i+1}.png"); fig.savefig(p,dpi=110); plt.close(fig); caminhos.append(p)
    # GIF animado a partir dos quadros
    from PIL import Image
    ims=[Image.open(p).convert("P",palette=Image.ADAPTIVE) for p in caminhos]
    ims[0].save(os.path.join(BASE,"fig","passo_a_passo.gif"),save_all=True,append_images=ims[1:],duration=1800,loop=0)
    # imagens estáticas para os slides: consulta e vizinhos
    for nome,modo,t,s in [("consulta","qry",quadros[7][2],quadros[7][3]),("vizinhos","nbr",quadros[8][2],quadros[8][3])]:
        fig=desenhar(7,modo,t); sub(fig,s); fig.savefig(os.path.join(BASE,"fig",nome+".png"),dpi=130); plt.close(fig)
    # BFS x Dijkstra
    G=nx.Graph(); G.add_weighted_edges_from(EDGES)
    p1=nx.shortest_path(G,"A","E"); p2=nx.shortest_path(G,"A","E",weight="weight")
    fig,axs=plt.subplots(1,2,figsize=(11,4.4))
    for ax,p,col,t in [(axs[0],p1,TEAL,"BFS (ignora pesos): A→C→E, 2 arestas, custo 12"),(axs[1],p2,ORANGE,"Dijkstra (usa pesos): A→C→B→D→E, custo 10")]:
        pe=list(zip(p,p[1:]))
        nx.draw_networkx_nodes(G,POS,ax=ax,node_color=[col if n in p else NAVY for n in G],node_size=1000)
        nx.draw_networkx_labels(G,POS,ax=ax,font_color="white",font_size=14,font_weight="bold")
        nx.draw_networkx_edges(G,POS,ax=ax,width=2,edge_color="#9CA3AF"); nx.draw_networkx_edges(G,POS,ax=ax,edgelist=pe,width=5,edge_color=col)
        nx.draw_networkx_edge_labels(G,POS,edge_labels={(u,v):w for u,v,w in EDGES},ax=ax,font_size=12,bbox=dict(fc="white",ec="none",pad=1))
        ax.set_title(t,fontsize=13,fontweight="bold"); ax.axis("off"); ax.margins(.15)
    fig.tight_layout(); fig.savefig(os.path.join(BASE,"fig","caminho.png"),dpi=200); plt.close(fig)

gerar_visuais()
print("Pronto! Veja a pasta fig/ (passo_a_passo.gif, consulta.png, vizinhos.png, caminho.png e os gráficos).")
