# 🎬 Ifstorm : chaîne YouTube « Et si… ? » 100 % automatisée

Tous les deux jours (réglable), GitHub Actions fabrique et publie une vidéo de scénario hypothétique
(« Et si la Terre arrêtait de tourner ? ») **et** son Short vertical, sans intervention.

```
 1. Sujet        idées perso (data/idees.txt) > Claude + tendances Google, sans doublon (data/history.json)
 2. Script       Claude : accroche en 3 s, escalade dans le temps, fin avec la prochaine question
 3. Voix off     ElevenLabs, voix de narrateur fixe, horodatage mot à mot
 4. Visuels      Runware : images Seedream 5.5 + 3 à 5 clips animés MiniMax H3 Lite (accroche, moments forts)
 5. Montage      FFmpeg : zoom/panoramique + particules sur les images fixes, sous-titres animés,
                 musique avec ducking
                 → version longue 16:9 + Short 9:16
 6. Miniature    image IA + gros titre, titre / description avec chapitres / tags
 7. Upload       YouTube Data API v3, flag « contenu synthétique » activé
 8. Planning     GitHub Actions, 1 vidéo tous les 2 jours (validation manuelle par défaut)
```

---

## Sommaire

1. [Tester tout de suite, sans aucune clé](#1-tester-tout-de-suite-sans-aucune-clé)
2. [Créer les clés API](#2-créer-les-clés-api)
3. [Choisir la voix du narrateur](#3-choisir-la-voix-du-narrateur)
4. [Connecter YouTube (OAuth + refresh token)](#4-connecter-youtube-oauth--refresh-token)
5. [Ajouter les secrets dans GitHub](#5-ajouter-les-secrets-dans-github)
6. [Premier lancement et validation manuelle](#6-premier-lancement-et-validation-manuelle)
7. [Passer en publication 100 % automatique](#7-passer-en-publication-100--automatique)
8. [Réglages utiles](#8-réglages-utiles)
9. [Coûts estimés](#9-coûts-estimés)
10. [Dépannage](#10-dépannage)

---

## 1. Tester tout de suite, sans aucune clé

Le mode **dry-run** fait tourner tout le pipeline (sujet, script de démonstration, voix factice,
images de test, montage complet, miniature) sans appeler aucune API ni rien publier.

**Sur GitHub :** onglet **Actions** > **Vidéo quotidienne** > **Run workflow** > coche *Dry-run* > **Run**.
Quand c'est fini, télécharge l'archive `video-…` en bas de la page du run : tu y trouves
`video_longue.mp4`, `short.mp4`, `miniature.jpg`, `script.json` et `metadata.json`.
Tant que `ANTHROPIC_API_KEY` n'existe pas, le lancement quotidien tourne d'ailleurs automatiquement en dry-run.

**Sur ton ordinateur** (Python 3.10+ et FFmpeg requis) :

```bash
pip install -r requirements.txt
python -m etsi run --dry-run                 # vidéos dans output/<date>-<sujet>/
python -m etsi run --dry-run --language en   # même chose en anglais
python -m pytest -q                          # tests automatiques
```

> En dry-run la voix est muette (ou robotique si `espeak-ng` est installé) : c'est normal.

---

## 2. Créer les clés API

| Service | Où | Nom du secret GitHub |
|---|---|---|
| Claude (script + idées) | [console.anthropic.com](https://console.anthropic.com) > *API Keys* | `ANTHROPIC_API_KEY` |
| ElevenLabs (voix) | [elevenlabs.io](https://elevenlabs.io) > profil > *API Keys* | `ELEVENLABS_API_KEY` |
| Runware (images, vidéos) | [runware.ai](https://runware.ai) > *Dashboard* > *API Keys* | `RUNWARE_API_KEY` |

Pense à mettre un peu de crédit sur Anthropic et Runware, et à choisir un abonnement ElevenLabs
suffisant (voir [Coûts](#9-coûts-estimés)).

*Optionnel, si tu préfères un autre générateur d'images :* `FAL_KEY` (fal.ai) ou
`REPLICATE_API_TOKEN` (Replicate), puis la variable `VISUALS_PROVIDER` = `fal` ou `replicate`.

---

## 3. Choisir la voix du narrateur

1. Sur ElevenLabs, ouvre **Voices** > **Voice Library** et cherche une voix grave de narrateur
   (filtres : langue *French*, usage *Narrative & Story* ou *Documentary*). Ajoute-la à « My Voices ».
2. Dans « My Voices », clique sur les « … » de la voix > **Copy voice ID**.
3. Ce sera le secret (ou la variable) `ELEVENLABS_VOICE_ID`. La même voix sera utilisée pour toutes les vidéos.

Le modèle `eleven_multilingual_v2` (qualité maximale) parle aussi bien français qu'anglais avec la même voix.
Ne le remplace pas par Flash ou Turbo : moins chers, mais la voix est nettement moins naturelle.

---

## 4. Connecter YouTube (OAuth + refresh token)

À faire avec le compte Google propriétaire de la chaîne.

1. **Projet Google Cloud** : sur [console.cloud.google.com](https://console.cloud.google.com),
   crée un projet (ex : « et-si-youtube »).
2. **Activer l'API** : *API et services* > *Bibliothèque* > « YouTube Data API v3 » > **Activer**.
3. **Écran de consentement** (*Google Auth Platform*) : type **Externe**, nom de l'appli, ton e-mail.
   Dans *Audience*, ajoute le compte de la chaîne comme **utilisateur test**.
4. **Client OAuth** : *Clients* (ou *Identifiants*) > *Créer* > type **Application de bureau**.
   Télécharge le JSON : son contenu complet va dans le secret GitHub **`YOUTUBE_CLIENT_SECRET_JSON`**.
5. **Refresh token, sans rien installer (recommandé)** : onglet **Actions** > **Obtenir le refresh token YouTube**
   > *Run workflow* (champ vide). Le résumé du run donne un lien Google : ouvre-le, choisis la chaîne,
   accepte. Tu arrives sur une page `localhost` qui ne se charge pas : copie son adresse complète,
   relance le workflow en la collant dans le champ **code**. Le résumé affiche le refresh token :
   copie-le dans le secret **`YOUTUBE_REFRESH_TOKEN`**, puis supprime ce run.

   **Ou, sur ton ordinateur** :
   ```bash
   pip install google-auth-oauthlib
   python scripts/get_youtube_token.py --client-secret chemin/vers/client_secret_xxx.json
   ```
   Un navigateur s'ouvre : connecte-toi, **choisis la chaîne**, accepte (clique *Paramètres avancés* >
   *Continuer* si Google affiche « application non validée » : c'est ta propre appli).
   Le script affiche la valeur du secret **`YOUTUBE_REFRESH_TOKEN`**.

### ⚠️ Tant que l'application est en mode « Test » et non auditée

C'est la situation de départ, et le pipeline fonctionne quand même, avec deux limites :

| Limite | Conséquence | Comment la lever |
|---|---|---|
| **Mode « Test »** : Google invalide le refresh token au bout de **7 jours** | le run échoue avec un message « Refresh token YouTube refusé » | relancer `get_youtube_token.py` chaque semaine et mettre à jour `YOUTUBE_REFRESH_TOKEN`, **ou** cliquer *Publier l'application* (passage « En production », aucune validation Google requise pour ton propre usage) |
| **Projet API non audité** : YouTube **verrouille en privé** toutes les vidéos envoyées par l'API | les vidéos arrivent bien sur la chaîne mais restent privées, même en mode `auto` ; ni le workflow « Publier » ni YouTube Studio ne peuvent les passer en public | remplir le formulaire [YouTube API Services – Audit and Quota Extension](https://support.google.com/youtube/contact/yt_api_form) (usage : « upload automatisé de mes propres vidéos sur ma propre chaîne ») ; compter de quelques jours à quelques semaines |

En attendant l'audit, la phase de validation reste utile : tu regardes les vidéos privées dans
YouTube Studio pour juger la qualité. Si tu veux en publier une avant l'audit, télécharge le
`.mp4` depuis l'onglet Actions et mets-le en ligne à la main dans YouTube Studio
(coche « contenu altéré ou synthétique » : oui).

Pour que la miniature personnalisée soit acceptée, la chaîne doit être **vérifiée par téléphone**
([youtube.com/verify](https://www.youtube.com/verify)).

---

## 5. Ajouter les secrets dans GitHub

Dépôt > **Settings** > **Secrets and variables** > **Actions** :

**Secrets** (onglet *Secrets* > *New repository secret*) :

| Secret | Obligatoire |
|---|---|
| `ANTHROPIC_API_KEY` | oui |
| `ELEVENLABS_API_KEY` | oui |
| `ELEVENLABS_VOICE_ID` | oui (peut aussi être une variable) |
| `RUNWARE_API_KEY` | oui (sauf si tu utilises fal / Replicate) |
| `YOUTUBE_CLIENT_SECRET_JSON` | pour publier : JSON complet du client OAuth « Application de bureau » |
| `YOUTUBE_REFRESH_TOKEN` | pour publier : donné par `scripts/get_youtube_token.py` |

**Variables** (onglet *Variables*, toutes facultatives) :

| Variable | Valeurs | Effet |
|---|---|---|
| `PUBLISH_MODE` | `manual` (défaut) / `review` / `auto` | mise en ligne à la main, upload privé + validation, ou publication directe |
| `VISUALS_PROVIDER` | `runware` (défaut) / `fal` / `replicate` | générateur d'images |
| `ANIMATE_CLIPS` | `true` (défaut) / `false` | clips animés MiniMax H3 Lite pour l'accroche et les moments forts |

**Langue** : la chaîne est en anglais (`channel.language: en` dans `config.yaml`), avec une **piste audio
française doublée** (`voice.dub`) : Claude adapte la narration en français, Hugo la lit, chaque scène est calée
sur la scène anglaise, et le pipeline livre `audio_fr_short.mp3` (même durée que la vidéo, musique et bruitages
compris), `sous-titres_en_*.srt`, `sous-titres_fr_*.srt` et, dans `a_copier.txt`, le titre/la description en
français et la marche à suivre dans YouTube Studio (Langues > Ajouter une langue > Doublage). Coût voix ≈ ×2.
Pour revenir au tout-français : `language: fr` (la piste doublée est alors ignorée).

Les secrets YouTube peuvent arriver plus tard : sans eux, la vidéo est générée (et téléchargeable
dans l'onglet Actions) mais pas envoyée.

---

## 6. Premier lancement et validation manuelle

Lance **Actions** > **Vidéo quotidienne** > **Run workflow** (sans cocher dry-run).
Tu peux imposer un sujet dans le champ « question ».

En mode `manual` (par défaut, tant que l'audit API n'est pas accepté) :

1. Rien n'est envoyé par l'API (les vidéos seraient verrouillées en privé).
2. Une **issue GitHub « À publier : … »** est ouverte avec le lien vers les fichiers
   (`video_longue.mp4`, `short.mp4`, `miniature.jpg`, `a_copier.txt`) et le titre,
   la description et les tags prêts à copier.
3. Tu importes les vidéos dans YouTube Studio, laisses « Contenu modifié ou synthétique » sur Non (animation non réaliste),
   publies, puis fermes l'issue.

Une fois l'audit accepté, passe la variable `PUBLISH_MODE` à `review` :


1. Les deux vidéos (longue + Short) sont envoyées sur YouTube **en privé**, avec la miniature.
2. Une **issue GitHub « À valider : … »** est ouverte avec les liens YouTube Studio.
3. Tu regardes, puis tu publies :
   - soit dans YouTube Studio (visibilité > Public),
   - soit via **Actions** > **Publier une vidéo validée** > colle les IDs indiqués dans l'issue.

   ⚠️ Avant l'audit API (étape 4), ce passage en public est bloqué par YouTube.
4. Tu fermes l'issue. Tu peux activer les notifications GitHub pour recevoir l'issue par e-mail.

Ensuite, le workflow tourne tout seul **un jour sur deux à 15 h UTC** (16 h à Paris en hiver).

---

## 7. Passer en publication 100 % automatique

Quand les vidéos te conviennent, que l'audit API YouTube est accepté et que l'application
OAuth est « En production » (voir étape 4) :
crée la variable `PUBLISH_MODE` = `auto`. Les vidéos seront publiées directement en public,
sans issue. Pour revenir en arrière : `PUBLISH_MODE` = `review`.

---

## 8. Réglages utiles

Tout est dans [`config.yaml`](config.yaml) (commenté). Les plus importants :

- **Fréquence** : la ligne `cron` de [`.github/workflows/video-quotidienne.yml`](.github/workflows/video-quotidienne.yml)
  (`0 15 */2 * *` = un jour sur deux ; `0 15 * * *` = tous les jours, à réserver au forfait ElevenLabs Pro).
- **Durée** : `script.target_minutes` (7 min par défaut) et `script.short_max_seconds`.
- **Tes idées** : écris des questions dans [`data/idees.txt`](data/idees.txt), elles passent en priorité.
  La « prochaine vidéo » annoncée en fin d'épisode y est ajoutée automatiquement, pour tenir la promesse.
- **Doublons** : `data/history.json` garde tous les sujets traités ; `topics.similarity_threshold`
  règle la sévérité.
- **Style visuel** : `visuals.style_suffix` (ajouté à chaque prompt d'image).
- **Clips animés** : `visuals.animate` : `clips_long` (4 par défaut, 3 à 5 conseillé), `clips_short`,
  `clip_seconds` (6 s), `resolution` (480p/768p). Le premier plan est toujours animé (accroche), puis
  les scènes que Claude marque comme « moments forts ». Si un plan dure plus longtemps que le clip,
  la fin du plan repasse sur l'image fixe en zoom lent.
- **Images fixes** : zoom lent / panoramique (`video.ken_burns_zoom`) et poussières lumineuses
  (`video.particles`, opacité et densité réglables).
- **Musique** : dépose des pistes libres de droits dans [`assets/music/`](assets/music/LISEZMOI.md).
- **Sous-titres** : police, taille, couleurs dans `video.subtitles`.
- **Modèle Claude** : `llm.model` (`claude-opus-5-5` par défaut) et `llm.effort`.
- Toute clé peut être surchargée par une variable d'environnement `ETSI__SECTION__CLE`
  (ex : `ETSI__SCRIPT__TARGET_MINUTES=10`).

Commandes locales :

```bash
python -m etsi run                         # génère + publie selon publish.mode
python -m etsi run --no-upload             # génère sans publier
python -m etsi run --question "Et si la Lune disparaissait ?"
python -m etsi topic                       # affiche le prochain sujet
python -m etsi publish ID_VIDEO ID_SHORT   # passe des vidéos privées en public
```

### Ajouter un autre générateur d'images

Crée une classe dans `etsi/visuals/` qui hérite de `ImageProvider` et implémente
`generate(prompt, width, height, out)`, puis ajoute-la à `PROVIDERS` dans `etsi/visuals/__init__.py`.

---

## 9. Coûts estimés

Pour une vidéo de 7 min + un Short (ordre de grandeur, à vérifier sur les grilles tarifaires) :

| Poste | Estimation |
|---|---|
| Claude Opus 5.5 (idées + script) | ~0,20 à 0,50 $ |
| ElevenLabs Multilingual v2 (~8 000 caractères = 8 000 crédits par vidéo) | forfait **Creator** (121 000 crédits/mois) ≈ 15 vidéos/mois, d'où le rythme d'une vidéo tous les 2 jours ; pour une vidéo par jour, passer au **Pro** et changer le cron |
| Visuels Runware (Seedream 5.5 ~0,02 $/image + 4 à 5 clips MiniMax H3 Lite) | budget visé ~0,70 à 1 $ ; à ajuster avec `clips_long`, `clip_seconds`, `resolution: 480p` et le nombre d'images |
| GitHub Actions | gratuit pour un dépôt public ; ~15 à 30 min/jour sur un dépôt privé (2 000 min/mois offertes) |
| YouTube API | gratuit (quota de 10 000 unités/jour, un upload ≈ 1 600) |

Pour réduire : baisse `script.target_minutes`, `llm.effort: medium`, ou désactive le Short (`publish.upload_short: false`).

---

## 10. Dépannage

| Problème | Solution |
|---|---|
| Le run quotidien est en dry-run | `ANTHROPIC_API_KEY` n'est pas défini dans les secrets |
| « Refresh token YouTube refusé » / `invalid_grant` | appli OAuth en mode « Test » (expiration à 7 jours) : relance `get_youtube_token.py` et mets à jour le secret, ou publie l'appli |
| Vidéos bloquées en privé malgré `auto` | projet API pas encore audité (étape 4) |
| `YOUTUBE_CLIENT_SECRET_JSON n'est pas un JSON valide` | colle le contenu entier du fichier téléchargé, accolades comprises |
| Miniature refusée | chaîne non vérifiée par téléphone |
| `quotaExceeded` | trop d'uploads dans la journée (quota 10 000 unités) |
| Le push de l'historique échoue | Settings > Actions > General > *Workflow permissions* : **Read and write** |
| Sujet en double | baisse `topics.similarity_threshold` (ex : 0,45) |

### Règles YouTube à respecter

- Le flag **« contenu altéré ou synthétique »** (`containsSyntheticMedia`) est désactivé (animation non réaliste, choix de Bryan) ;
  et la description mentionne l'usage de l'IA.
- YouTube peut démonétiser le « contenu répétitif ou produit en masse » : garde des scripts soignés,
  varie les sujets, relis au début (mode `review`), et privilégie la qualité au volume.

---

## Structure du dépôt

```
etsi/
  topics.py         choix du sujet, tendances, anti-doublons
  scriptwriter.py   prompts Claude (version longue, Short, métadonnées)
  llm.py            appel API Anthropic (sortie JSON validée)
  voice.py          ElevenLabs + horodatage des mots
  visuals/          runware.py, fal.py, replicate.py, placeholder.py (dry-run)
  render.py         montage FFmpeg
  subtitles.py      sous-titres animés (.ass)
  music.py          musique de fond
  thumbnail.py      miniature
  youtube.py        upload + publication
  pipeline.py       orchestration
scripts/get_youtube_token.py
.github/workflows/  video-quotidienne.yml, publier.yml, tests.yml
data/               history.json, idees.txt
```
