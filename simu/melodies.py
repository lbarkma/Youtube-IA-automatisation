"""Mélodies du domaine public jouées note par note : chaque rebond joue la note suivante.

Uniquement des airs libres de droits (traditionnels ou compositeurs morts depuis plus de 70 ans), pour éviter
les réclamations Content ID. Les notes sont des numéros MIDI (60 = do central).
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
