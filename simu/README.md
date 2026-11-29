# 2e chaîne : simulations « Can the ball escape? »

Shorts 100 % calculés (physique + image + son) : aucun crédit ElevenLabs, aucune IA générative.

Pour éviter le « contenu répétitif » de YouTube, **chaque épisode a une règle nouvelle**.
Épisode 1 (`balle_chrono.py`) : un chrono tourne, chaque rebond coûte 0,25 s, chaque anneau franchi rend 3 s.
La balle doit sortir des 10 anneaux avant 0.

```
pip install -r simu/requirements.txt   # + ffmpeg
python -m simu.balle_chrono --search 4000              # liste les graines avec la fin la plus serrée
python -m simu.balle_chrono --seed 2384 --out out/ep1.mp4
```

La recherche de graine garde les parties gagnées avec moins d'1 s restante, de 26 à 42 s,
avec des frayeurs (chrono très bas) et sans passage de plus de 7 s sans anneau cassé.
