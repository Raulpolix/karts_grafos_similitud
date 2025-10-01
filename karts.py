import math
import networkx as nx
import matplotlib.pyplot as plt


categorias = {
    "KZ2": {
        "producto": "kart",
        "color": "#C62828",            
        "cilindrada_cc": 125,
        "hp": 48,
        "cambio": True,               
        "refrigeracion": "agua",
        "tiempos": 2,                 
        "arranque": "empuje",
        "edad": "senior",
        "peso_min_kg": 175,
        "estilo": "competicion",
        "motores_tipicos": ["TM KZ", "Vortex KZ"],
        "marcas_populares": ["Tony Kart", "CRG", "Birel ART"]
    },
    "OK": {
        "producto": "kart",
        "color": "#1565C0",
        "cilindrada_cc": 125,
        "hp": 38,
        "cambio": False,              
        "refrigeracion": "agua",
        "tiempos": 2,
        "arranque": "empuje",
        "edad": "senior",
        "peso_min_kg": 145,
        "estilo": "competicion",
        "motores_tipicos": ["Vortex OK"],
        "marcas_populares": ["Tony Kart", "Kart Republic", "CRG"]
    },
    "OK-Junior": {
        "producto": "kart",
        "color": "#26A69A",
        "cilindrada_cc": 125,
        "hp": 30,
        "cambio": False,
        "refrigeracion": "agua",
        "tiempos": 2,
        "arranque": "empuje",
        "edad": "junior",
        "peso_min_kg": 140,
        "estilo": "competicion",
        "motores_tipicos": ["IAME OK-J", "Vortex OK-J"],
        "marcas_populares": ["Tony Kart", "Birel ART"]
    },
    "Mini": {
        "producto": "kart",
        "color": "#F9A825",
        "cilindrada_cc": 60,
        "hp": 12,
        "cambio": False,
        "refrigeracion": "aire",
        "tiempos": 2,
        "arranque": "empuje",
        "edad": "mini",
        "peso_min_kg": 110,
        "estilo": "competicion",
        "motores_tipicos": ["IAME Mini"],
        "marcas_populares": ["Tony Kart"]
    },
    "Rotax Senior": {
        "producto": "kart",
        "color": "#6A1B9A",
        "cilindrada_cc": 125,
        "hp": 30,
        "cambio": False,
        "refrigeracion": "agua",
        "tiempos": 2,
        "arranque": "electrico",     
        "edad": "senior",
        "peso_min_kg": 162,
        "estilo": "competicion",
        "motores_tipicos": ["Rotax Max"],
        "marcas_populares": ["Birel ART", "Sodi", "Tony Kart"]
    },
    "Rental": {
        "producto": "kart",
        "color": "#455A64",
        "cilindrada_cc": 390,
        "hp": 13,
        "cambio": False,
        "refrigeracion": "aire",
        "tiempos": 4,
        "arranque": "electrico",
        "edad": "rental",
        "peso_min_kg": 180,
        "estilo": "ocio",
        "motores_tipicos": ["Honda GX390"],
        "marcas_populares": ["Sodi"]
    },
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def color_similarity(hex1, hex2):
   
    r1,g1,b1 = hex_to_rgb(hex1)
    r2,g2,b2 = hex_to_rgb(hex2)
    dist = math.sqrt((r1-r2)**2 + (g1-g2)**2 + (b1-b2)**2)
    max_dist = math.sqrt(3*(255**2))
    return 1 - dist/max_dist

def sim_num(x, y, min_val, max_val):
    
    if max_val == min_val:
        return 1.0
    return 1 - abs(x - y) / (max_val - min_val)


W_COLOR = 0.15
W_CAT   = 0.45  
W_NUM   = 0.40   

CATEGORICOS = ["producto", "cambio", "refrigeracion", "tiempos", "arranque", "edad", "estilo"]
NUMERICOS   = ["cilindrada_cc", "hp", "peso_min_kg"]


rangos = {k: (min(c[k] for c in categorias.values()), max(c[k] for c in categorias.values()))
          for k in NUMERICOS}

def similitud(cat_a, cat_b):
    A, B = categorias[cat_a], categorias[cat_b]

    
    s_color = color_similarity(A["color"], B["color"])

    
    matches = sum(1 for k in CATEGORICOS if A[k] == B[k])
    s_cat = matches / len(CATEGORICOS)

    
    s_nums = []
    for k in NUMERICOS:
        mn, mx = rangos[k]
        s_nums.append(sim_num(A[k], B[k], mn, mx))
    s_num = sum(s_nums)/len(s_nums)

   
    return W_COLOR*s_color + W_CAT*s_cat + W_NUM*s_num

G = nx.Graph()
for nombre, attrs in categorias.items():
    G.add_node(nombre, **attrs)

nombres = list(categorias.keys())
for i in range(len(nombres)):
    for j in range(i+1, len(nombres)):
        a, b = nombres[i], nombres[j]
        w = similitud(a, b)
        if w > 0:   
            G.add_edge(a, b, weight=w)


def mas_similares(nombre, k=3):
    if nombre not in G:
        raise ValueError(f"{nombre} no existe")
    vecinos = [(v, G[nombre][v]["weight"]) for v in G[nombre]]
    vecinos.sort(key=lambda t: t[1], reverse=True)
    return vecinos[:k]


print("Top similares a 'OK':")
for v, w in mas_similares("OK", 3):
    print(f"  - {v}: similitud = {w:.3f}")

print("\nTop similares a 'KZ2':")
for v, w in mas_similares("KZ2", 3):
    print(f"  - {v}: similitud = {w:.3f}")


pos = nx.spring_layout(G, seed=7)
plt.figure(figsize=(11, 8))
node_colors = [categorias[n]["color"] for n in G.nodes()]
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1800, edgecolors="black")
nx.draw_networkx_labels(G, pos, font_size=9, font_weight="bold")

weights = [G[u][v]["weight"] for u, v in G.edges()]
edge_widths = [1 + 6*w for w in weights]  
nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.7)

plt.title("Semejanza entre categorías de kart (ponderada)")
plt.axis("off")
plt.tight_layout()
plt.show()
