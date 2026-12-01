"""Mélodies connues jouées note par note : chaque rebond joue la note suivante.

Saison "christmas"/"any" : airs libres de droits (traditionnels, compositeurs morts depuis plus de 70 ans).
Saison "pop" : airs connus récents (jeux, films), demandés par Bryan le 01/12 comme ZenShapes. Ils restent
protégés même joués note par note : risque de réclamation Content ID (revenus reversés à l'ayant droit), rarement
d'avertissement. Surveiller les réclamations dans YouTube Studio et prévenir Bryan de tout avertissement.
Les notes sont des numéros MIDI (60 = do central).
"""

from __future__ import annotations

import numpy as np

MELODIES = {
    # James Lord Pierpont, 1857
    "jingle_bells": {
        "name": "Jingle Bells", "season": "christmas",
        "notes": [76, 76, 76, 76, 76, 76, 76, 79, 72, 74, 76, 77, 77, 77, 77, 77, 76, 76, 76, 76, 76, 74, 74, 76,
                  74, 79, 76, 76, 76, 76, 76, 76, 76, 79, 72, 74, 76, 77, 77, 77, 77, 77, 76, 76, 76, 79, 79, 77,
                  74, 72],
    },
    # chant traditionnel anglais
    "we_wish_you": {
        "name": "We Wish You a Merry Christmas", "season": "christmas",
        "notes": [67, 72, 72, 74, 72, 71, 69, 69, 69, 74, 74, 76, 74, 72, 71, 67, 67, 76, 76, 77, 76, 74, 72, 69,
                  67, 67, 69, 74, 71, 72],
    },
    # Mykola Leontovych, 1914 (ostinato)
    "carol_of_the_bells": {
        "name": "Carol of the Bells", "season": "christmas",
        "notes": [70, 69, 70, 67] * 4 + [74, 72, 74, 70] * 4 + [79, 77, 75, 74, 72, 70, 69, 70, 69, 67],
    },
    # traditionnel
    "deck_the_halls": {
        "name": "Deck the Halls", "season": "christmas",
        "notes": [79, 77, 76, 74, 72, 74, 76, 72, 74, 76, 77, 74, 76, 74, 72, 71, 72,
                  79, 77, 76, 74, 72, 74, 76, 72, 74, 76, 77, 74, 76, 74, 72, 71, 72],
    },
    # Beethoven, 1824
    "ode_to_joy": {
        "name": "Ode to Joy", "season": "any",
        "notes": [76, 76, 77, 79, 79, 77, 76, 74, 72, 72, 74, 76, 76, 74, 74,
                  76, 76, 77, 79, 79, 77, 76, 74, 72, 72, 74, 76, 74, 72, 72],
    },
    # Beethoven, 1810
    "fur_elise": {
        "name": "Für Elise", "season": "any",
        "notes": [76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 68, 71, 72, 64,
                  76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 72, 71, 69],
    },
    # Grieg, 1875
    "mountain_king": {
        "name": "In the Hall of the Mountain King", "season": "any",
        "notes": [59, 61, 62, 64, 66, 62, 66, 65, 61, 65, 64, 60, 64,
                  59, 61, 62, 64, 66, 62, 66, 71, 69, 66, 62, 66, 69],
    },
    # chanson populaire russe (Korobeiniki), XIXe siècle
    "korobeiniki": {
        "name": "Korobeiniki", "season": "any",
        "notes": [76, 71, 72, 74, 72, 71, 69, 69, 72, 76, 74, 72, 71, 72, 74, 76, 72, 69, 69,
                  74, 77, 81, 79, 77, 76, 72, 76, 74, 72, 71, 71, 72, 74, 76, 72, 69, 69],
    },
    # Francisco Tárrega, Gran Vals (1902) = sonnerie Nokia : libre de droits
    "nokia": {
        "name": "Nokia ringtone (Gran Vals)", "season": "pop",
        "notes": [76, 74, 66, 68, 73, 71, 62, 64, 71, 69, 61, 64, 69] * 2,
    },
    # --- airs récents (protégés) ---
    "mario": {
        "name": "Super Mario Bros. theme", "season": "pop",
        "notes": [76, 76, 76, 72, 76, 79, 67, 72, 67, 64, 69, 71, 70, 69, 67, 76, 79, 81, 77, 79, 76, 72, 74, 71,
                  72, 67, 64, 69, 71, 70, 69, 67, 76, 79, 81, 77, 79, 76, 72, 74, 71],
    },
    "megalovania": {
        "name": "Megalovania", "season": "pop",
        "notes": [62, 62, 74, 69, 68, 67, 65, 62, 65, 67, 60, 60, 74, 69, 68, 67, 65, 62, 65, 67,
                  59, 59, 74, 69, 68, 67, 65, 62, 65, 67, 58, 58, 74, 69, 68, 67, 65, 62, 65, 67],
    },
    "hedwig": {
        "name": "Hedwig's Theme", "season": "pop",
        "notes": [71, 76, 79, 78, 76, 83, 81, 78, 76, 79, 78, 75, 77, 71, 71, 76, 79, 78, 76, 83, 86, 85, 84, 80,
                  84, 83, 82, 70, 79, 76],
    },
    "pirates": {
        "name": "He's a Pirate", "season": "pop",
        "notes": [57, 60, 62, 62, 62, 64, 65, 65, 65, 67, 64, 64, 62, 60, 60, 62, 57, 60, 62, 62, 62, 64, 65, 65,
                  65, 67, 64, 64, 62, 60, 62],
    },
}


def midi_freq(n: int) -> float:
    return 440.0 * 2 ** ((n - 69) / 12)


def music_box(freq: float, sr: int, dur: float = 0.9, amp: float = 0.32) -> np.ndarray:
    """Son de boîte à musique / piano clair : attaque nette, longue résonance pour lier les notes."""
    t = np.arange(int(sr * dur)) / sr
    env = np.exp(-t * 4.2) * np.minimum(1, t * 600)
    w = (np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 6)
         + 0.18 * np.sin(6 * np.pi * freq * t) * np.exp(-t * 9) + 0.06 * np.sin(2 * np.pi * freq * 4.2 * t) * np.exp(-t * 20))
    return w * env * amp


def pick(season: str, episode: int) -> str:
    keys = [k for k, m in MELODIES.items() if m["season"] in (season, "any")]
    seasonal = [k for k in keys if MELODIES[k]["season"] == season]
    pool = seasonal or keys
    return pool[episode % len(pool)]
