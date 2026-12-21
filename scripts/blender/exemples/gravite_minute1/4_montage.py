"""Écrit montage.json et son.json de la 1re minute « gravité » à partir de minutage.json et du découpage en plans.

  python 4_montage.py        (dans ce dossier ; à relancer si 0_minutage.py ou les plans de 3_scene.py changent)

DEBUTS = image de début de chaque plan (repères de 3_scene.py, relus dans scene.blend) ; la dernière image est FIN.
Épreuve SANS voix (21/12) : les répliques passent en sous-titres provisoires ; la voix les remplacera après le 26/12.
"""
import json

FPS, FIN = 24, 1876
DEBUTS = [1, 47, 97, 130, 197, 226, 271, 319, 354, 372, 390, 412, 458, 520, 550, 582, 635, 663, 699, 757, 793, 848, 942,
          976, 1021, 1036, 1051, 1066, 1086, 1120, 1193, 1236, 1285, 1343, 1393, 1438, 1510, 1606, 1641, 1692, 1763, 1796, 1823]
# plan n° (1 = premier) → réglages de montage
EXTRA = {
    12: {"secousse": [0.0, 0.35, 12]},                                  # minuit : toute la rue bascule
    13: {"secousse": [0.25, 0.5, 6]},                                   # l'eau dans la figure
    16: {"insert": "rendus/inserts/poignee", "flou": 22},               # la main se referme sur la 47
    20: {"cadre": [0.5, 0.42, 1.0, 1.15]},                              # « Ma glace ! »
    30: {"secousse": [0.0, 0.25, 8]},                                   # la glace s'écrase sur la casquette
    32: {"cadre": [0.5, 0.42, 1.0, 1.15]},                              # Lila furieuse
    39: {"insert": "rendus/inserts/toque", "flou": 22},                 # deux petits coups sur la table
    43: {"cadre": [0.5, 0.45, 1.0, 1.12]},                              # dernier plan : le héros, la tempête
}

m = json.load(open("minutage.json", encoding="utf-8")); L = m["lignes"]; T = [l["t0"] for l in L]; E = [l["t1"] for l in L]
AUBE, MINUIT, CHUTE = T[12], E[5], T[14] + 1.25
QUI = {"lila": "Lila", "garnier": "Mme Garnier", "gerard": "Gérard", "papa": "Papa"}

plans = []
bornes = DEBUTS + [FIN + 1]
for i, (a, b) in enumerate(zip(bornes, bornes[1:]), 1):
    p = {"src": "rendus/A", "de": round((a - 1) / FPS, 4), "duree": round((b - a) / FPS, 4)}
    p.update(EXTRA.get(i, {})); plans.append(p)

hab = [{"type": "cartouche", "t0": T[1], "t1": T[1] + 2.2, "texte": "23 h 59 min 50 s"},
       {"type": "cartouche", "t0": AUBE + 0.1, "t1": AUBE + 2.0, "texte": "6 h 00"},
       {"type": "cartouche", "t0": T[17] + 0.1, "t1": T[17] + 2.0, "texte": "6 h 05"}]
for l in L:
    txt = l["texte"] if l["qui"] == "narr" else f"{QUI.get(l['qui'], l['qui'])} : {l['texte']}"
    hab.append({"type": "sous_titre", "t0": l["t0"], "t1": l["t1"] + 0.25, "texte": txt, "qui": l["qui"]})

json.dump({"fps": FPS, "taille": [1280, 720], "son": "rendus/son.wav", "plans": plans, "habillage": hab},
          open("montage.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

D = FIN / FPS
tic = [[round(T[5] + k * 0.8, 2), "tic", 0.5] for k in range(3)] + [[round(T[1] + k, 2), "tic", 0.25] for k in range(3)]
son = {"duree": round(D, 2), "bpm": 96, "reverb": 0.08,
       "musiques": [{"type": "marimba", "debut": 0.0, "fin": T[5] - 0.2, "volume": 0.42},
                    {"type": "marimba", "debut": MINUIT + 0.6, "fin": T[22], "volume": 0.38},
                    {"type": "marimba_mineur", "debut": T[22] + 0.3, "fin": D, "volume": 0.4}],
       "ambiances": [[0, AUBE, "nuit", 0.5], [AUBE, T[17], "aube", 0.5], [T[17], D, "interieur", 0.45]],
       "bruits": tic + [
           [0.0, "whoosh", 0.35], [E[2] - 0.5, "pop", 0.25],
           [MINUIT, "cloche", 0.7], [MINUIT, "bascule", 0.6],
           [T[6] + 0.25, "eau", 0.55], [E[9] - 1.5, "whoosh", 0.3],
           [T[11] - 0.05, "whoosh", 0.3],
           [AUBE, "cloche", 0.6], [AUBE + 0.15, "bascule", 0.45],
           [T[13] + 0.0, "plop", 0.3], [T[13] + 0.63, "pop", 0.3], [T[13] + 1.25, "miaou", 0.45], [T[13] + 1.86, "boing", 0.5],
           [CHUTE - 1.1, "chute", 0.45], [CHUTE, "plop", 0.6],
           [T[17] + 0.2, "porte", 0.55],
           [plans[38]["de"] + 0.55, "toc", 0.8], [plans[38]["de"] + 0.95, "toc", 0.8],
           [T[22], "radio", 0.45], [T[22] + 2.2, "tonnerre", 0.6], [T[22] + 2.4, "tenue", 0.35, D - T[22] - 2.4]]}
json.dump(son, open("son.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(plans), "plans,", len(hab), "habillages,", len(son["bruits"]), "bruits, durée", round(D, 2))
