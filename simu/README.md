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

## Automatisation : 3 Shorts par jour (`ruleball.py`)

Workflow `.github/workflows/ruleball-quotidien.yml` (12 h, 17 h et 20 h, heure de Paris en hiver,
avec un cron de secours 40 min après chacun) :

| Créneau | Format | Module | Règles qui tournent |
|---|---|---|---|
| 0 (12 h) | « Can it escape? » | `balle_chrono.py` | chrono, balle qui grossit, ouvertures qui rétrécissent |
| 1 (17 h) | « Every bounce = +1 ball » | `multiplication.py` | +1 / +2 / 50 % × ouverture qui s'agrandit / gravité qui monte |
| 2 (20 h) | « Which color wins? » | `color_wars.py` | 2, 3 ou 4 couleurs × +1 balle / dernier plus rapide / accélération |

Chaque épisode prend la règle du format la moins récemment utilisée (jamais celle de l'épisode
précédent), cherche la graine qui donne la fin la plus serrée, vérifie la vidéo (durée, 1080x1920,
son, mouvement) puis la publie en **public** sur RuleBall par l'API (secret
`RULEBALL_YOUTUBE_REFRESH_TOKEN`, contenu synthétique = Non, pas de miniature).
L'historique (`ruleball_history.json`) évite les doublons et numérote les épisodes.

Vérifier sans publier : `python -m simu.ruleball --slot 1 --dry-run` (ou lancer le workflow à la main,
« dry_run » coché). Ifstorm n'est pas concerné : ses vidéos restent mises en ligne à la main.
