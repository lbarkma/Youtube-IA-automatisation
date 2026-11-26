"""Schémas de données échangés entre les étapes du pipeline."""

from __future__ import annotations

from pydantic import BaseModel, Field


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
    visual_prompts: list[str] = Field(description="1 à 3 prompts d'image en anglais, un par plan")
    highlight: bool = Field(default=False, description="true pour les 3 ou 4 scènes les plus spectaculaires "
                                                       "(elles recevront un vrai clip vidéo animé)")


class ShortScene(BaseModel):
    narration: str
    visual_prompt: str = Field(description="Prompt d'image en anglais, cadrage vertical")


class VideoScript(BaseModel):
    question: str
    scenes: list[Scene]
    short_scenes: list[ShortScene]
    youtube_title: str
    youtube_description: str
    tags: list[str]
    short_title: str
    thumbnail_text: str = Field(description="2 à 4 mots en MAJUSCULES pour la miniature")
    thumbnail_prompt: str = Field(description="Prompt d'image en anglais pour le fond de la miniature")
    next_episode_teaser: str = Field(description="La prochaine question annoncée en fin de vidéo")


class WordTiming(BaseModel):
    word: str
    start: float
    end: float


class AudioSegment(BaseModel):
    path: str
    duration: float
    words: list[WordTiming]
