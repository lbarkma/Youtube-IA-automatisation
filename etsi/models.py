"""Schémas de données échangés entre les étapes du pipeline."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------- animation 2D (moteur etsi/anim/engine.html)
Background = Literal["bedroom", "bedroom_night", "kitchen", "living_room", "street", "city_night", "school", "office",
                     "space", "earth", "park", "beach", "desert", "snow", "ocean", "hospital", "lab", "forest", "stage",
                     "cinema", "future_city", "rays", "red_alert", "blue_rays", "dark", "plain"]
Role = Literal["hero", "friend", "mom", "dad", "sister", "brother", "girl", "boy", "grandma", "grandpa", "teacher",
               "boss", "doctor", "scientist", "police", "baby", "alien", "robot", "stranger", "crowd"]
Action = Literal["idle", "walk", "run", "talk", "wave", "point", "jump", "celebrate", "shock", "scared", "laugh", "cry",
                 "sad", "think", "angry", "love", "sit", "sit_talk", "sleep", "lie", "fly", "fall", "float", "dance",
                 "eat", "phone", "tired", "strong", "shrink", "grow"]
Position = Literal["far_left", "left", "center_left", "center", "center_right", "right", "far_right"]
Camera = Literal["static", "zoom_in", "zoom_out", "pan_left", "pan_right", "closeup", "shake", "scroll"]
Effect = Literal["speed_lines", "rain", "snow", "leaves", "confetti", "stars", "hearts", "money", "fire", "explosion",
                 "zzz", "question", "exclamation", "idea", "sweat", "clock", "night", "red_alert", "flash"]
Motion = Literal["float", "fly_across", "fly_across_left", "fall", "rise", "orbit", "pop", "grow", "shake", "behind",
                 "ground", "above_head"]


class AnimChar(BaseModel):
    role: Role = Field(description="hero = le « tu » de l'histoire (sweat turquoise), présent dans presque tous les plans")
    action: Action
    pos: Position = "center"
    facing: Literal["right", "left"] = "right"
    holding: str = Field(default="", description="Un emoji tenu en main (📱, ☕, 🍕…) ou vide")


class AnimProp(BaseModel):
    emoji: str = Field(description="Un seul emoji (objet, animal, planète, véhicule…)")
    motion: Motion = "float"
    count: int = Field(default=1, description="1 à 6")


class AnimShot(BaseModel):
    bg: Background
    camera: Camera = "static"
    chars: list[AnimChar] = Field(description="1 à 4 personnages")
    fx: list[Effect] = Field(default_factory=list, description="0 à 2 effets")
    props: list[AnimProp] = Field(default_factory=list, description="0 à 2 objets emoji animés")
    label: str = Field(default="", description="Gros chiffre ou mot-clé affiché (ex : « 1000 KM/H », « 6 MOIS »), sinon vide")



class TopicIdea(BaseModel):
    question: str = Field(description="La question « Et si… ? » complète, dans la langue de la chaîne")
    angle: str = Field(description="L'angle scientifique / narratif en une phrase")
    curiosity_score: int = Field(description="Potentiel de curiosité / clic, de 1 à 10")
    visual_score: int = Field(description="Potentiel visuel spectaculaire, de 1 à 10")


class TopicIdeas(BaseModel):
    ideas: list[TopicIdea]


class Scene(BaseModel):
    time_label: str = Field(description="Repère temporel de l'escalade (ex : « 1 seconde après », « 10 ans plus tard »)")
    narration: str = Field(description="Texte lu par le narrateur pour cette scène")
    shots: list[AnimShot] = Field(description="Plans animés successifs de la scène, un toutes les 2 à 4 secondes")
    keywords: list[str] = Field(default_factory=list, description="2 à 4 mots de la narration à surligner en jaune")
    highlight: bool = Field(default=False, description="true pour les 3 ou 4 scènes les plus spectaculaires")


class ShortScene(BaseModel):
    narration: str
    shots: list[AnimShot] = Field(description="1 à 3 plans animés, un toutes les 2 à 3 secondes de narration")
    keywords: list[str] = Field(default_factory=list, description="1 à 3 mots de la narration à surligner en jaune")


class VideoScript(BaseModel):
    question: str
    scenes: list[Scene]
    short_scenes: list[ShortScene]
    youtube_title: str
    youtube_description: str
    tags: list[str]
    short_title: str
    thumbnail_text: str = Field(description="2 à 4 mots en MAJUSCULES pour la miniature")
    thumbnail_shot: AnimShot = Field(description="Plan unique, très expressif, servant de fond à la miniature")
    next_episode_teaser: str = Field(description="La prochaine question annoncée en fin de vidéo")


class WordTiming(BaseModel):
    word: str
    start: float
    end: float


class AudioSegment(BaseModel):
    path: str
    duration: float
    words: list[WordTiming]
