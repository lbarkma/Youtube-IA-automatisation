# Découpage : une seule histoire, lisible sans un mot (13 s). Mêmes temps pour la version 16:9 (A) et 9:16 (V).
FPS = 24
T = [0.0, 0.9, 1.7, 2.8, 5.2, 6.3, 7.6, 8.8, 9.9, 10.7, 11.75, 13.0]   # début de chaque plan, puis la fin
D = T[-1]; N = int(round(D * FPS))
F = lambda t: int(round(t * FPS)) + 1
