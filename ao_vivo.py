"""
Experimento AO VIVO: matriz de adjacência x lista de adjacência.

Abre uma janela que se atualiza enquanto o experimento roda:
  - a matriz se preenchendo (blocos mais escuros = mais arestas),
  - o tamanho de cada lista de adjacência crescendo,
  - o status da fase atual (gerar, memória, inserção, consulta, vizinhos),
  - os gráficos comparativos ganhando um ponto a cada densidade concluída.

Uso:  python ao_vivo.py            (V = 1000)
      python ao_vivo.py 500        (outro número de vértices, ex.: 500)
Requer: pip install numpy matplotlib
Obs.: o desenho da janela acontece ENTRE os trechos cronometrados, então
      não entra nas medições de tempo.
"""
import sys, time, random, tracemalloc
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

random.seed(42)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
DENS = [0.001, 0.005, 0.01, 0.05, 0.1, 0.3]
B = 25  # a matriz é desenhada em B x B blocos
NAVY, TEAL, ORANGE, GRAY = "#1F3A5F", "#2A9D8F", "#E76F51", "#6B7280"


class MatrizAdj:
    def __init__(s, n): s.n = n; s.M = [[0] * n for _ in range(n)]
    def add(s, u, v, w=1): s.M[u][v] = w; s.M[v][u] = w
    def has(s, u, v): return s.M[u][v] != 0
    def nbrs(s, u): return [v for v, x in enumerate(s.M[u]) if x != 0]


class ListaAdj:
    def __init__(s, n, pond=True): s.n = n; s.pond = pond; s.L = [[] for _ in range(n)]
    def add(s, u, v, w=1):
        if s.pond: s.L[u].append((v, w)); s.L[v].append((u, w))
        else: s.L[u].append(v); s.L[v].append(u)
    def has(s, u, v): return any(x[0] == v for x in s.L[u]) if s.pond else v in s.L[u]
    def nbrs(s, u): return [x[0] for x in s.L[u]] if s.pond else list(s.L[u])


def gen_edges(n, d):
    m = int(d * n * (n - 1) / 2); S = set()
    while len(S) < m:
        u, v = random.randrange(n), random.randrange(n)
        if u != v: S.add((min(u, v), max(u, v)))
    return [(u, v, random.randint(1, 20)) for u, v in S]


# ------------------------- janela ao vivo -------------------------
plt.ion()
fig = plt.figure(figsize=(16, 9))
try: fig.canvas.manager.set_window_title("Experimento ao vivo: matriz x lista")
except Exception: pass
gs = GridSpec(2, 4, figure=fig, height_ratios=[1.15, 1], hspace=0.42, wspace=0.32, left=0.05, right=0.98, top=0.92, bottom=0.08)

ax_h = fig.add_subplot(gs[0, 0])
im = ax_h.imshow(np.zeros((B, B)), cmap="Blues", vmin=0, vmax=1, interpolation="nearest")
ax_h.set_title("Matriz: onde há arestas", fontsize=12); ax_h.set_xticks([]); ax_h.set_yticks([])
ax_d = fig.add_subplot(gs[0, 1])
(ln_d,) = ax_d.plot(range(N), np.zeros(N), color=ORANGE, lw=1.2)
ax_d.set_title("Lista: tamanho da lista de cada vértice", fontsize=12); ax_d.set_xlabel("vértice"); ax_d.set_ylabel("nº de vizinhos")
ax_s = fig.add_subplot(gs[0, 2:]); ax_s.axis("off")
status = ax_s.text(0, 1, "", va="top", ha="left", fontsize=15, family="monospace", color=NAVY)

specs = [("Memória (MB)", "mem", False), ("Inserção (µs/aresta)", "ins", False),
         ("Consulta (µs)", "qry", True), ("Vizinhos de um vértice (µs)", "enu", True)]
axs, lines = {}, {}
for i, (tit, key, logy) in enumerate(specs):
    a = fig.add_subplot(gs[1, i]); a.set_title(tit, fontsize=12); a.set_xscale("log"); a.grid(alpha=.25)
    a.set_xlabel("densidade (%)")
    if logy: a.set_yscale("log")
    axs[key] = a
    lines[key + "_mat"], = a.plot([], [], "o-", color=NAVY, lw=2, label="Matriz")
    lines[key + "_lis"], = a.plot([], [], "o-", color=ORANGE, lw=2, label="Lista")
    if key == "mem":
        lines["mem_lis_u"], = a.plot([], [], "o--", color=TEAL, lw=2, label="Lista (não pond.)")
    a.legend(frameon=False, fontsize=9)
for a in [ax_d] + list(axs.values()):
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)

H = np.zeros((B, B)); data = {k: [] for k in lines}; xs = []


def refresh():
    fig.canvas.draw_idle(); fig.canvas.flush_events(); plt.pause(0.001)


def show_status(i, d, m, fase, prog=None, extra=""):
    barra = ""
    if prog is not None:
        n = int(prog * 24); barra = "[" + "#" * n + "." * (24 - n) + f"] {int(prog * 100):3d}%"
    status.set_text(f"Densidade {d*100:g}%  ({i+1}/{len(DENS)})\nV = {N}   arestas = {m:,}\n\n"
                    f"Fase: {fase}\n{barra}\n\n{extra}".replace(",", "."))
    refresh()


def add_point(key, x, y):
    data[key].append(y); ln = lines[key]; ln.set_data(xs[:len(data[key])], data[key])
    axs[key.split("_")[0]].relim(); axs[key.split("_")[0]].autoscale_view()


def chunks(seq, k):
    k = max(1, min(k, len(seq))); return np.array_split(np.arange(len(seq)), k)


# ------------------------- experimento -------------------------
resultados = []
for i, d in enumerate(DENS):
    show_status(i, d, 0, "gerando as arestas aleatórias...")
    E = gen_edges(N, d); m = len(E); xs.append(d * 100); r = {"d": d, "m": m}

    # 1) memória (tracemalloc), sem desenhar durante a construção
    mem = {}
    for nome, cls, args in [("mat", MatrizAdj, ()), ("lis", ListaAdj, (True,)), ("lis_u", ListaAdj, (False,))]:
        show_status(i, d, m, f"medindo memória: {nome}")
        tracemalloc.start(); g = cls(N, *args)
        for u, v, w in E: g.add(u, v, w)
        mem[nome] = tracemalloc.get_traced_memory()[0] / 1e6; tracemalloc.stop(); del g
    for k in ("mat", "lis", "lis_u"): add_point("mem_" + k, d * 100, mem[k])
    r.update({"mem_mat": mem["mat"], "mem_lis": mem["lis"], "mem_lis_u": mem["lis_u"]})

    # 2) inserção cronometrada, em pedaços, com a janela atualizando entre eles
    H[:] = 0; im.set_data(H); ln_d.set_ydata(np.zeros(N))
    estruturas = {}
    for nome, g in [("mat", MatrizAdj(N)), ("lis", ListaAdj(N, True))]:
        if nome == "lis": ln_d.set_ydata(np.zeros(N))
        total = 0.0; feito = 0
        for idx in chunks(E, min(40, m // 200)):  # lotes grandes o bastante para o cronômetro não dominar
            lote = [E[j] for j in idx]
            t = time.perf_counter()
            for u, v, w in lote: g.add(u, v, w)
            total += time.perf_counter() - t; feito += len(lote)
            if nome == "mat":
                for u, v, _ in lote:
                    bu, bv = u * B // N, v * B // N; H[bu, bv] += 1; H[bv, bu] += 1
                im.set_data(H); im.set_clim(0, max(1, H.max()))
            else:
                deg = np.array([len(l) for l in g.L]); ln_d.set_ydata(deg); ax_d.set_ylim(0, max(1, deg.max() * 1.1))
            show_status(i, d, m, f"inserindo arestas na {'MATRIZ' if nome == 'mat' else 'LISTA'}", feito / m,
                        f"tempo médio até agora: {total / feito * 1e6:.3f} µs/aresta")
        r["ins_" + nome] = total / m * 1e6; estruturas[nome] = g
    add_point("ins_mat", d * 100, r["ins_mat"]); add_point("ins_lis", d * 100, r["ins_lis"])

    # 3) consulta de aresta (5000 pares aleatórios)
    qs = [(random.randrange(N), random.randrange(N)) for _ in range(5000)]
    for nome, g in estruturas.items():
        total = 0.0; feito = 0
        for idx in chunks(qs, 10):
            t = time.perf_counter()
            for j in idx: g.has(*qs[j])
            total += time.perf_counter() - t; feito += len(idx)
            show_status(i, d, m, f"consultando arestas na {'MATRIZ' if nome == 'mat' else 'LISTA'}", feito / len(qs),
                        f"tempo médio até agora: {total / feito * 1e6:.3f} µs/consulta")
        r["qry_" + nome] = total / len(qs) * 1e6
    add_point("qry_mat", d * 100, r["qry_mat"]); add_point("qry_lis", d * 100, r["qry_lis"])

    # 4) enumeração de vizinhos de todos os vértices
    for nome, g in estruturas.items():
        total = 0.0; feito = 0
        for idx in chunks(list(range(N)), 10):
            t = time.perf_counter()
            for u in idx: g.nbrs(int(u))
            total += time.perf_counter() - t; feito += len(idx)
            show_status(i, d, m, f"listando vizinhos na {'MATRIZ' if nome == 'mat' else 'LISTA'}", feito / N,
                        f"tempo médio até agora: {total / feito * 1e6:.3f} µs/vértice")
        r["enu_" + nome] = total / N * 1e6
    add_point("enu_mat", d * 100, r["enu_mat"]); add_point("enu_lis", d * 100, r["enu_lis"])

    resultados.append(r); del estruturas
    show_status(i, d, m, "densidade concluída", 1.0,
                f"memória  matriz {r['mem_mat']:.2f} MB | lista {r['mem_lis']:.2f} MB")

status.set_text(f"EXPERIMENTO CONCLUÍDO\nV = {N}\n\nFeche a janela para encerrar.")
print(f"\n{'dens':>6} {'arestas':>9} {'mem mat/lis (MB)':>18} {'consulta (µs)':>16} {'vizinhos (µs)':>16}")
for r in resultados:
    print(f"{r['d']*100:5g}% {r['m']:9d} {r['mem_mat']:8.2f}/{r['mem_lis']:<8.2f} "
          f"{r['qry_mat']:7.2f}/{r['qry_lis']:<7.2f} {r['enu_mat']:7.1f}/{r['enu_lis']:<7.2f}")
plt.ioff(); plt.show()
