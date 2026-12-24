"""Schémas de données échangés entre les étapes du pipeline."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------- animation 2D (moteur etsi/anim/engine.html)
# Vocabulaire (listé dans le prompt ; les champs restent des str : un schéma tout en enums est refusé par l'API)
Background = Literal["bedroom", "bedroom_night", "kitchen", "living_room", "street", "bus_stop", "bus", "city_night",
                     "school", "hallway", "cafeteria", "office", "hospital", "lab", "supermarket", "bathroom", "party",
                     "cinema", "stage", "dark_room", "park", "beach", "forest", "snow", "desert", "rooftop", "road",
                     "space", "earth", "ocean", "future_city", "black", "rays", "red_alert", "blue_rays", "dark", "plain"]
Role = Literal["hero", "friend", "mom", "dad", "sister", "brother", "girl", "boy", "grandma", "grandpa", "teacher",
               "boss", "doctor", "scientist", "police", "baby", "alien", "robot", "stranger", "crowd"]
Action = Literal["idle", "walk", "run", "sneak", "talk", "sit_talk", "wave", "point", "jump", "celebrate", "cheer", "shock",
                 "scared", "laugh", "cry", "sad", "think", "angry", "love", "sit", "sleep", "lie", "fly", "fall", "float",
                 "dance", "eat", "drink", "phone", "read", "write", "type", "play", "tired", "strong", "facepalm", "shrug",
                 "clap", "hug", "push", "look_around", "bow", "shrink", "grow"]
Position = Literal["far_left", "left", "center", "right", "far_right"]
Camera = Literal["static", "zoom_in", "zoom_out", "pan_left", "pan_right", "shake", "tilt_up", "scroll", "scroll_left"]
Framing = Literal["wide", "medium", "closeup", "extreme", "over_shoulder", "insert"]
Mood = Literal["", "day", "night", "lamp", "sunset", "flashback", "dream", "danger", "frozen", "gloomy", "hope", "morning", "warm"]
Move = Literal["", "enter_left", "enter_right", "exit_left", "exit_right", "cross", "approach", "drop_in"]
Effect = Literal["speed_lines", "rain", "snow", "leaves", "confetti", "stars", "hearts", "money", "fire", "explosion",
                 "zzz", "question", "exclamation", "idea", "sweat", "clock", "night", "red_alert", "flash"]
Item = Literal["console", "console_broken", "tv", "laptop", "phone", "phone_cracked", "desk", "table", "chair", "stool",
               "bus", "car", "bike", "cat", "dog", "pizza", "burger", "fries", "bowl", "glass", "cup", "cookie", "cake",
               "apple", "book", "paper", "envelope", "backpack", "clock", "alarm_clock", "money", "coin", "trophy", "gift",
               "crown", "heart", "heart_broken", "brain", "bulb", "star", "rocket", "plane", "house", "tree", "sun", "moon",
               "earth", "planet", "cloud", "ball", "guitar", "umbrella", "trash", "door", "lamp", "traffic_light",
               "pedestrian_light", "mic", "controller", "wallet", "key", "syringe", "bed", "sofa", "fridge", "plant",
               "boat", "fire", "ghost", "skull", "calendar", "school_bag", "headphones"]
Place = Literal["ground", "on_desk", "on_table", "wall", "behind", "hand", "drive_across", "above_head", "orbit",
                "fly_across", "fly_across_left", "fall", "rise", "pop", "big", "float"]
Motion = Literal["float", "fly_across", "fly_across_left", "fall", "rise", "orbit", "pop", "grow", "shake", "behind",
                 "ground", "above_head"]
Sfx = Literal["whoosh", "whoosh2", "pop", "boing", "impact", "thud", "ding", "sparkle", "rise", "fall", "scratch", "laugh",
              "ooh", "aww", "heartbeat", "tick", "alarm", "boom", "run", "footsteps", "notif", "cash", "door", "horn", "sad",
              "drumroll", "splash", "wind", "glass", "magic", "gulp", "crunch", "type", "game", "bell", "kiss"]


class AnimChar(BaseModel):
    role: str = Field(description="hero = le « tu » de l'histoire (sweat turquoise), présent dans presque tous les plans")
    action: str
    pos: Position = "center"
    facing: Literal["auto", "right", "left"] = "auto"
    move: Move = ""
    holding: str = Field(default="", description="Objet tenu en main (nom d'Item : phone, controller, book…) ou vide")
    outfit: str = Field(default="", description="Couleur du haut si la narration la cite (yellow, red…), sinon vide")
    moving: bool = Field(default=False, description="Ambiance frozen (temps figé) : ce personnage bouge quand même (le héros bouge toujours)")


class AnimItem(BaseModel):
    name: str
    place: str = "ground"
    count: int = Field(default=1, description="1 à 6")
    label: str = Field(default="", description="Texte court écrit dessus (note sur une copie, date d'un calendrier…)")


class AnimProp(BaseModel):
    emoji: str = Field(description="Ancien format, ne plus utiliser : préférer items")
    motion: Motion = "float"
    count: int = 1


class AnimShot(BaseModel):
    says: str = Field(default="", description="Les 3 à 6 mots de la narration sur lesquels ce plan commence, copiés exactement")
    bg: str
    framing: Framing = "wide"
    camera: Camera = "static"
    mood: Mood = ""
    chars: list[AnimChar] = Field(default_factory=list, description="0 à 4 personnages")
    focus: int = Field(default=0, description="Index du personnage que la caméra cadre")
    items: list[AnimItem] = Field(default_factory=list, description="0 à 3 objets dessinés, placés dans le décor")
    fx: list[str] = Field(default_factory=list, description="0 à 2 effets")
    thought: str = Field(default="", description="Bulle de pensée au-dessus du personnage cadré : un Item ou 1-2 mots")
    big: str = Field(default="", description="Plan choc : grand chiffre rouge sur fond noir (ex : « 7 »)")
    label: str = Field(default="", description="Carton texte court, lignes séparées par « / » (ex : « ELLE / 10 ANS »)")
    tag: str = Field(default="", description="Étiquette de coin (ex : « J-10 »)")
    sfx: list[str] = Field(default_factory=list, description="0 à 2 bruitages en plus des automatiques")


class TopicIdea(BaseModel):
    question: str = Field(description="La question « Et si… ? » complète, dans la langue de la chaîne")
    angle: str = Field(description="L'angle scientifique / narratif en une phrase")
    curiosity_score: int = Field(description="Potentiel de curiosité / clic, de 1 à 10")
    visual_score: int = Field(description="Potentiel visuel spectaculaire, de 1 à 10")


class TopicIdeas(BaseModel):
    ideas: list[TopicIdea]


class Scene(BaseModel):
    time_label: str = Field(description="Repère temporel de la scène (heure précise « 10h47 » ou « Jour 3 »), sert aussi de chapitre")
    narration: str = Field(description="Texte lu par le narrateur pour cette scène")
    shots: list[AnimShot] = Field(description="Plans animés successifs de la scène, un toutes les 2 à 4 secondes")
    keywords: list[str] = Field(default_factory=list, description="2 à 4 mots de la narration à surligner en jaune")
    highlight: bool = Field(default=False, description="true pour les 3 ou 4 scènes les plus spectaculaires")


class ShortScene(BaseModel):
    narration: str
    shots: list[AnimShot] = Field(description="1 à 3 plans animés, un toutes les 2 à 3 secondes de narration (la 1re short_scene : 3 ou 4 plans très courts)")
    keywords: list[str] = Field(default_factory=list, description="1 à 3 mots de la narration à surligner en jaune")


class VideoScript(BaseModel):
    question: str
    scenes: list[Scene]
    short_scenes: list[ShortScene]
    youtube_title: str
    youtube_description: str
    tags: list[str]
    short_title: str
    thumbnail_text: str = Field(description="1 à 3 mots en MAJUSCULES qui nomment le concept, compréhensibles sans le titre")
    thumbnail_thoughts: list[str] = Field(default_factory=list, description=
        "1 à 8 pensées très courtes (1 à 3 mots) affichées en bulles : une par personnage secondaire, "
        "ou autour du héros s'il est seul")
    thumbnail_prompt: str = Field("", description=
        "En anglais : description de l'illustration de miniature (style viral, gros plans, émotions exagérées). "
        "« the hero » à GAUCHE, l'autre personnage éventuel à DROITE, une bulle de pensée blanche VIDE par pensée")
    thumbnail_other_label: str = Field("", description="Étiquette du 2e personnage (ex. « TA CRUSH », « TON PROF »), ou vide")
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
