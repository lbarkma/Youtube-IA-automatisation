"""Miniatures « style TOI » (09/12, modèle de Bryan : longue TOI « Tu as dormi pendant tous les cours… »).

Recette de la référence : illustration manga très colorée, salle de classe lumineuse, DEUX persos en gros plan qui
s'opposent (un calme / un choqué), DEUX objets qui racontent l'histoire, émotions énormes (sueur, rougeur, zZZ).
Le texte (2 mots jaunes + flèche) est ajouté ensuite en retouche (scripts/thumb_toi_texte.py).
Usage : RUNWARE_API_KEY=... python scripts/thumb_toi.py   → assets/thumb_toi/<variante>_<modèle>_<n>.png
"""
from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
OUT = Path("assets/thumb_toi")
MODELS = [("google:4@3", 2752, 1536)]   # 13/12 Bryan : UNE seule miniature, UN seul modèle (crédits Runware)   # openai:4@1 = modèle refusé

STYLE = ("bright colorful anime-style YouTube thumbnail illustration, clean thick dark outlines, soft cel shading, "
         "very saturated warm colors, sunny classroom light, big exaggerated cartoon expressions, sharp focus, "
         "high detail, no text, no letters, no numbers except those described, no watermark")
LUCAS = ("a skinny 12-year-old cartoon schoolboy with a big round head, messy brown hair, a band-aid on his forehead, "
         "a purple black eye, wearing a grey-blue hoodie")
DYLAN = ("a smug teenage bully cartoon boy with a black baseball cap and a red hoodie, cracking his knuckles, "
         "evil confident grin")

VARIANTS = {
    "A_telephone": (f"Two characters side by side at school desks in a bright sunny classroom full of blurred students. "
                    f"Left, close-up: {LUCAS}, terrified, sweat drops, staring at a smartphone in his shaking hands "
                    "whose screen shows a big red notification badge. Right, close-up: " + DYLAN + ", leaning over "
                    "and looking at him. Empty space at the top for a title"),
    "B_toilettes": (f"Close-up of {LUCAS} in the foreground at his desk, eyes wide with fear, sweat, hand clutching a "
                    "small handwritten note. Behind him in the classroom, " + DYLAN + " and two laughing friends point "
                    "at him; a wall clock shows 9:54. Empty space at the top left for a title"),
}

# 13/12 exemple demandé par Bryan : « Et si tu recommençais ta vie mais avec tous tes souvenirs ? »
HERO = ("a 6-year-old cartoon boy with a big perfectly round WHITE head (no skin color, like a white ball), small dark round eyes, "
        "thick dark purple outlines, wearing a tiny blue hoodie, calm smug confident half-smile like an adult")
VARIANTS = {
    "C_souvenirs_tableau": (f"Bright sunny kindergarten classroom with colorful drawings on the walls and blurred little kids. "
                            f"Center-left, close-up: {HERO}, standing on a small chair in front of a green chalkboard completely filled "
                            "with very advanced math equations and a stock market chart going up, chalk in hand, looking back at the viewer. "
                            "Right, close-up: a young female teacher, jaw dropped, eyes popping out, sweat drops, dropping her coffee mug. "
                            "Empty space at the top right for a title"),
    "D_souvenirs_bebe": (f"Cozy bright bedroom. Left, close-up: a baby version of the character (big perfectly round WHITE head, small dark "
                         "round eyes, thick dark purple outlines) sitting in a wooden crib, wearing a onesie, calmly holding a smartphone showing "
                         "a green stock chart going up and a lottery ticket in the other hand, smug adult smile. Right, close-up: his young "
                         "mother and father, both totally shocked, eyes huge, sweat drops, the father dropping a baby bottle. "
                         "Empty space at the top for a title"),
}


# 13/12 v3 : Bryan veut le style des miniatures MrCoolBoy (@Ton_Histoire99) : anime/manga chibi très saturé, contours noirs épais,
# héros = ado aux cheveux bruns en bataille et sweat bleu, ÉNORME texte de 1-3 mots en haut (police BD très grasse arrondie,
# lettres blanches et jaunes, épais contour noir), étiquette « TOI » + flèche rouge, split-screen pour les histoires de temps.
STYLE = ("vibrant anime manga chibi style YouTube thumbnail, glossy big anime eyes, thick black outlines, cel shading, ultra saturated colors, "
         "high contrast, sharp focus, clean, professional French YouTube thumbnail like the channel MrCoolBoy, family friendly")
BOY = "a 13-year-old anime boy with messy brown hair and a blue hoodie"
TXT = ("huge bold rounded comic-book letters, white and bright yellow letters with a very thick black outline and slight 3D shadow, "
       "spelled exactly")
VARIANTS = {
    "K_age_split": (f"Split-screen thumbnail divided by a jagged diagonal line. Left half, warm orange background: {BOY} as a tiny 7-year-old kid "
                    "drowning in his oversized blue hoodie, sleeves hanging, shocked face. Right half, purple background: the SAME boy as an "
                    "80-year-old grandpa with white hair, white mustache, wrinkles and a cane, wearing the same blue hoodie, grinning. In the "
                    "center between them, a big glowing red twin-bell alarm clock with a golden age dial. Top left text: \"7 ANS\", top right "
                    f"text: \"80 ANS\", both in {TXT}. A small white tag \"TOI\" with a red arrow pointing at the kid"),
    "L_age_reveil": (f"Close-up of {BOY} sitting in his bed in the morning, smug confident smirk, turning the golden wheel of a big red twin-bell "
                     "alarm clock that shoots magic sparkles; the dial shows the numbers 7, 13, 30, 80. Right side: his shocked mother with a hair bun, "
                     "eyes huge, sweat drops, dropping a coffee mug. Bright bedroom, sun rays. Top of the image, very large text "
                     f"\"QUEL ÂGE ?!\" in {TXT}. A small white tag \"TOI\" with a red arrow pointing at the boy"),
    "M_age_30": (f"Split-screen thumbnail. Left half: {BOY} with a normal 13-year-old face, labelled \"13 ANS\". Right half: the same boy now a "
                 "tall 30-year-old man with a stubble beard, still in the same too-tight blue hoodie, at a school desk among small kids, smug grin, "
                 "while a teacher with round glasses screams in shock behind him. Big red alarm clock in the middle. Bottom text "
                 f"\"30 ANS ?!\" and top-right label \"13 ANS\", in {TXT}"),
    "N_age_wow": ("Left, big close-up: a handsome 30-year-old anime man with messy brown hair and a short stubble beard, wearing a blue teen hoodie "
                  "that is far too small for him (sleeves too short, belly showing a bit), smug confident smirk, holding up a big glowing red twin-bell "
                  "alarm clock with a golden age dial. Right, big close-up: a very pretty, glamorous, clearly ADULT young woman in her late twenties, "
                  "long wavy auburn hair, stylish fitted red jacket and jeans, fully clothed, holding a coffee cup, blushing, jaw dropped in pure shock, "
                  "sparkles and hearts of surprise around her, in a sunny bakery street. Top text \"30 ANS ?!\" in " + TXT + ". A small white tag "
                  "\"TOI\" with a red arrow pointing at the man"),
}

# 13/12 prochaine longue (Bryan) : « Et si ta CRUSH ressentait TOUT ce que tu ressens ? », persos de 18 ANS ET PLUS (étudiants, coloc),
# style MrCoolBoy : séduisants, pose romantique, HABILLÉS, rien d'explicite. Pas de « chibi » (ferait des persos enfantins).
STYLE = ("vibrant modern romance anime style YouTube thumbnail, adult proportions, glossy anime eyes, thick black outlines, cel shading, "
         "ultra saturated colors, high contrast, sharp focus, professional French YouTube thumbnail like the channel MrCoolBoy, "
         "tasteful, fully clothed, family friendly")
MAN = ("a handsome 20-year-old anime university student, clearly an adult young man, messy brown hair, light stubble, "
       "wearing an open blue overshirt over a white t-shirt")
GIRL = ("a beautiful 20-year-old anime university student, clearly an adult young woman, long wavy chestnut hair, glossy big eyes, "
        "wearing a fitted cream knit sweater and jeans, fully clothed")
VARIANTS = {
    "O_crush_coloc": (f"Cozy modern shared student apartment kitchen at night with warm fairy lights. Left, close-up: {MAN}, leaning against "
                      "the counter, sipping hot coffee, smug teasing half-smile, a small glowing pink heart-shaped link between him and her. "
                      f"Right, close-up: {GIRL}, flushed bright red cheeks, hands on her cheeks, eyes wide, steam puffs from her head, "
                      "as if she feels his hot drink, little hearts and sparkles around her. Top text \"ELLE SENT TOUT\" in " + TXT +
                      ". A small white tag \"TOI\" with a red arrow pointing at the young man"),
    "P_crush_split": (f"Split-screen thumbnail divided by a jagged diagonal glowing pink line. Left half, blue background: {MAN} stubbing his "
                      "toe on a table leg, comic pain face, little stars. Right half, pink background: " + GIRL + ", in a university library, "
                      "jumping and grabbing her own foot with the exact same pain face, books flying, students staring. "
                      "Top text \"MÊME DOULEUR ?!\" in " + TXT + ". A small white tag \"TOI\" with a red arrow pointing at the young man"),
    "Q_crush_amphi": (f"Big university lecture hall, sunny. Foreground right: {GIRL}, sitting at the desk, blushing intensely, biting her lip, "
                      "hand on her chest over her heart, hearts bursting around her, embarrassed glance at the viewer. Background left: "
                      f"{MAN}, looking at her with a shy smile, his heart glowing through his shirt in the same rhythm as hers (two glowing "
                      "connected hearts). Top text \"ELLE SAIT ?!\" in " + TXT + ". A small white tag \"TOI\" with a red arrow pointing at the young man"),
}

# 13/12 8h27 Bryan : O/P/Q « pas du tout le style MrCoolBoy » + pas de barbe. Relevé sur ses 3 captures : semi-chibi brillant (grosses têtes,
# énormes yeux luisants), contours noirs très épais, éclairage néon rose/violet/bleu, guirlandes floues, étiquettes « TOI » / « TA CRUSH »
# en pastilles blanches + flèches courbes, texte géant EN BAS blanc + 1 mot jaune, écran coupé en diagonale. Persos 20 ans, rasés, habillés.
STYLE = ("glossy semi-chibi anime YouTube thumbnail in the exact style of the French channel MrCoolBoy: big expressive heads, huge shiny eyes "
         "with big white highlights, very thick dark outlines, smooth airbrushed cel shading, neon rim lighting, ultra saturated pink, purple and "
         "blue palette, blurry fairy lights bokeh, sticker-like white label boxes with thick black outline, huge bold rounded white text with a very "
         "thick black outline and one word in bright yellow. Both characters are young adults around 20 (university students sharing an apartment), "
         "clean-shaven, no beard, fully clothed, wholesome")
MAN = "a cute 20-year-old anime guy, clean-shaven, no beard, spiky messy brown hair, blue hoodie"
GIRL = "a cute 20-year-old anime girl with long wavy pink-blonde hair and a big pink bow, oversized pink hoodie"
LAB = ('white sticker label "TOI" with a curved blue arrow pointing at the guy, and a white sticker label "TA CRUSH" with a curved pink arrow '
       'pointing at the girl')
VARIANTS = {
    "R_crush_split_lit": (f"Split-screen divided by a diagonal line. Left half, blue neon bedroom at night with a digital clock 23:47: {MAN} lying in "
                          "bed under a plaid blanket, laughing hard at his phone, blushing, sweat drop. Right half, pink neon bedroom with fairy lights "
                          f"and a plush bunny: {GIRL}, sitting on her bed, blushing deep red, laughing and crying at the same time, wiggle lines, "
                          f"little hearts, feeling exactly what he feels. Top: {LAB}. Bottom huge text \"ELLE SENT TOUT\" with TOUT in yellow"),
    "S_crush_cafe": (f"Night shared apartment kitchen with neon purple light and fairy lights. Left, big close-up: {MAN}, eyes wide, sweating, "
                     "blushing, holding a steaming mug of hot coffee, realizing. Right, big close-up: " + GIRL + ", leaning towards him with a playful "
                     "wink and tongue out, blushing, fanning her face because she feels the hot coffee, hearts and steam around her. "
                     f"Top: {LAB}. Bottom huge text \"ELLE SENT TOUT ?!\" with SENT in yellow"),
    "T_crush_bulle": (f"Neon purple university hallway at night with blurred students. Left, big close-up: {MAN}, smug confident sideways smirk, "
                      "looking at her. Right, big close-up: " + GIRL + ", holding books against her chest, looking back over her shoulder, blushing "
                      "hard with a shy smile. Above her a white rounded speech pill with thick black outline that says \"100 % ♥\" in bold pink-black "
                      f"letters. Small white sticker label \"TOI\" with a curved arrow pointing at the guy. Bottom huge text \"ELLE SENT TOUT\" with TOUT in yellow"),
}

# 13/12 variante « séduisante » (feu vert coordinateur, Bryan voulait ce côté MrCoolBoy) : persos qui ont CLAIREMENT l'air adultes
# (proportions adultes, visages matures, PAS de chibi), tenue à la mode, clin d'œil charmeur, cœurs ; sans nudité ni pose explicite.
STYLE = ("glossy anime YouTube thumbnail in the style of the French channel MrCoolBoy: very thick dark outlines, smooth airbrushed cel shading, "
         "neon rim lighting, ultra saturated pink, purple and blue palette, blurry fairy lights bokeh, sticker-like white label boxes with thick "
         "black outline, huge bold rounded white text with a very thick black outline and one word in bright yellow. Adult anime proportions, "
         "mature adult faces, NOT chibi. Both characters are clearly adults in their early twenties, fully clothed, no nudity, tasteful")
MAN = "a handsome 22-year-old anime guy, clearly an adult, clean-shaven, no beard, spiky messy brown hair, blue hoodie"
GIRL = ("a gorgeous 22-year-old anime woman, clearly an adult with mature features, long wavy pink-blonde hair with a pink bow, wearing a trendy "
        "pink off-the-shoulder knit top and a short black pleated skirt, glossy lips, confident flirty look")
LAB = ('white sticker label "TOI" with a curved blue arrow pointing at the guy, and a white sticker label "TA CRUSH" with a curved pink arrow '
       'pointing at the woman')
VARIANTS = {
    "U_crush_clin": (f"Night shared apartment kitchen with purple neon and fairy lights. Left, big close-up: {MAN}, eyes wide, blushing red, sweat "
                     f"drops, holding a steaming mug of hot coffee. Right, big close-up: {GIRL}, leaning on the counter towards him, playful flirty "
                     "wink, finger on her lips, blushing, fanning herself because she feels his hot coffee, pink hearts floating around her. "
                     f"Top: {LAB}. Bottom huge text \"ELLE SENT TOUT ?!\" with SENT in yellow"),
    "V_crush_soiree": (f"Student party in a neon pink and purple apartment, blurred dancing young adults. Left, big close-up: {MAN}, flustered, "
                       f"hand on his chest, blushing hard, sweat drops. Right, big close-up: {GIRL}, looking at the viewer over her shoulder with a "
                       "confident charming smile and a wink, hand on her heart, blushing, hearts bursting around her. "
                       f"Top: {LAB}. Bottom huge text \"ELLE SENT TOUT\" with TOUT in yellow"),
}

# 13/12 10h Bryan : « très sexy et sensuelle en mode adulte ». Persos clairement ADULTES (~24 ans, visages et corps adultes, PAS chibi),
# glamour façon miniature YouTube : tenues moulantes / maillot à la piscine, regard sensuel ; JAMAIS de nudité ni de pose explicite.
STYLE = ("glossy anime YouTube thumbnail in the style of the French channel MrCoolBoy: very thick dark outlines, smooth airbrushed cel shading, "
         "neon rim lighting, ultra saturated pink, purple and blue palette, sticker-like white label boxes with thick black outline, huge bold "
         "rounded white text with a very thick black outline and one word in bright yellow. Mature adult anime proportions and faces, NOT chibi. "
         "Both characters are clearly adults around 24. Glamorous and alluring but no nudity, no explicit pose, YouTube-safe")
MAN = "a handsome 24-year-old anime man, clearly an adult, clean-shaven, no beard, spiky messy brown hair"
GIRL = ("a stunning glamorous 24-year-old anime woman, clearly an adult with mature features and an adult figure, long wavy pink-blonde hair, "
        "glossy lips, sultry half-lidded eyes")
LAB = ('white sticker label "TOI" with a curved blue arrow pointing at the man, and a white sticker label "TA CRUSH" with a curved pink arrow '
       'pointing at the woman')
VARIANTS = {
    "W_crush_soiree": (f"Glamorous neon rooftop party at night. Left, big close-up: {MAN} in a blue shirt, blushing hard, sweating, frozen. Right, "
                       f"big close-up: {GIRL}, in a tight red satin evening dress with thin straps, hand on her hip, looking at the viewer with a "
                       "sensual smile and a wink, blushing, pink hearts floating. "
                       f"Top: {LAB}. Bottom huge text \"ELLE SENT TOUT\" with TOUT in yellow"),
    "X_crush_piscine": (f"Sunny university swimming pool, turquoise water, sparkles. Left, big close-up: {MAN}, in a blue hoodie on the poolside, "
                        f"eyes wide, nose slightly red, blushing. Right: {GIRL}, standing at the pool edge in a pink one-piece swimsuit with a "
                        "pareo, wet hair, confident sensual look over her shoulder at him, blushing, hearts. "
                        f"Top: {LAB}. Bottom huge text \"ELLE SENT TOUT ?!\" with SENT in yellow"),
    "Y_crush_coloc": (f"Shared apartment living room at night, purple neon and fairy lights. Left, big close-up: {MAN} in a blue hoodie on the sofa, "
                      f"blushing, sweat drops, holding a game controller. Right: {GIRL}, leaning in the doorway in a fitted black crop top and "
                      "high-waisted jeans, biting her lip with a sultry wink, hand on her heart, blushing, pink hearts. "
                      f"Top: {LAB}. Bottom huge text \"ELLE SENT TOUT\" with TOUT in yellow"),
}

# 13/12 10h16 Bryan : écran coupé comme sa réf (2 chambres séparées par une barre, elle ressent ce qu'il fait). Sensations DRÔLES seulement
# (piment, douche glacée), jamais de sous-entendu sexuel. Style chibi néon de la v2 (non séduisant).
STYLE = ("glossy semi-chibi anime YouTube thumbnail in the exact style of the French channel MrCoolBoy: big expressive heads, huge shiny eyes "
         "with big white highlights, very thick dark outlines, smooth airbrushed cel shading, neon rim lighting, ultra saturated pink, purple and "
         "blue palette, blurry fairy lights bokeh, comic emotion marks, huge bold rounded comic letters with very thick black outline. Both "
         "characters are university students, clean-shaven, no beard, fully clothed, wholesome comedy")
MAN = "a cute anime guy, clean-shaven, no beard, spiky messy brown hair, blue hoodie"
GIRL = "a cute anime girl with long wavy pink-blonde hair and a big pink bow, oversized pink hoodie"
LAB = ('big comic label "TOI" in white letters with a curved blue arrow pointing at the guy, and big comic label "TA CRUSH" with "CRUSH" in pink '
       'letters and a curved pink arrow pointing at the girl, little yellow impact marks next to each label')
VARIANTS = {
    "Z_crush_brulante": (f"Split-screen divided by a thick white diagonal bar. Left half, blue-tiled bathroom full of thick white steam: {MAN}, "
                         "seen from the shoulders up behind a frosted shower glass door, hair wet, face bright red, eyes squeezed, screaming "
                         "\"AÏE\" because the shower water is boiling hot, red heat waves and steam everywhere. Right half, pink neon bedroom with "
                         f"fairy lights, a neon heart and a bunny lamp: {GIRL}, sitting on her bed fully dressed, face bright red like a tomato, "
                         "huge comic sweat drops, steam coming out of her head and ears, fanning herself with both hands, a thermometer about to "
                         f"burst next to her, shaking lines. Top: {LAB}"),
}

# 13/12 10h33 Bryan : douche brûlante en écran coupé, mais persos ADULTES (style v4 glamour, ~24 ans, PAS chibi). Elle a CHAUD (comique),
# tenue à la mode, sans nudité ni sous-entendu sexuel ; lui vu des épaules vers le haut derrière une vitre embuée.
STYLE = ("glossy anime YouTube thumbnail in the style of the French channel MrCoolBoy: very thick dark outlines, smooth airbrushed cel shading, "
         "neon rim lighting, ultra saturated pink, purple and blue palette, comic emotion marks, huge bold rounded comic letters with very thick "
         "black outline. Mature adult anime proportions and faces, NOT chibi. Both characters are clearly adults around 24. Glamorous, no nudity, "
         "YouTube-safe comedy")
MAN = "a handsome 24-year-old anime man, clearly an adult, clean-shaven, no beard, wet spiky brown hair"
GIRL = ("a stunning glamorous 24-year-old anime woman, clearly an adult with mature features, long wavy pink-blonde hair, glossy lips, wearing a "
        "trendy pink off-the-shoulder knit top and high-waisted jeans")
LAB = ('big comic label "TOI" in white letters with a curved blue arrow pointing at the man, and big comic label "TA CRUSH" with "CRUSH" in pink '
       'letters and a curved pink arrow pointing at the woman, little yellow impact marks next to each label')
VARIANTS = {
    "AA_crush_brulante_adulte": (f"Split-screen divided by a thick white diagonal bar. Left half, blue-tiled bathroom full of thick white steam: {MAN}, "
                                 "seen only from the shoulders up behind a fogged frosted shower glass, face bright red, eyes squeezed, shouting "
                                 "\"AÏE\" because the water is boiling hot, red heat waves. Right half, pink neon bedroom with fairy lights and a neon "
                                 f"heart: {GIRL}, sitting on her bed, overheating, cheeks bright red, comic sweat drops, steam puffing from her head, "
                                 "fanning herself with a hand fan, shocked open mouth, a red thermometer bursting next to her. " f"Top: {LAB}"),
}

# 13/12 10h55 Bryan : on part sur les miniatures de TOI (elles marchent mieux que celles de MrCoolBoy). Recette TOI (relevé de la chaîne) :
# héros à grosse tête BLANCHE ronde (petits yeux noirs ronds) en sweat bleu + sac à dos, 1 perso secondaire CHOQUÉ (sueur, yeux exorbités),
# décor de jour très coloré et ensoleillé, 1-2 objets qui racontent le pouvoir, étiquettes BD avec flèches (« IL COURT À 300 km/h » /
# « 60 km/h »), parfois un compteur. Texte BD blanc/jaune contour noir épais, pas de côté sexy.
STYLE = ("bright colorful cartoon YouTube thumbnail in the exact style of the French channel TOI: clean thick dark outlines, soft cel shading, "
         "very saturated sunny colors, big exaggerated cartoon expressions, detailed sunny background, sharp focus, comic-book label boxes "
         "with bold white or yellow letters and thick black outline, red curved arrows, family friendly")
HERO = ("the hero: a cartoon boy with a big perfectly round WHITE head (no skin color, like a white ball), small dark round eyes, small mouth, "
        "thick dark outlines, wearing a blue hoodie, dark jeans, white sneakers and a black backpack")
VARIANTS = {
    "AB_age_vieux": (f"Sunny French schoolyard full of colorful kids. Left, big close-up: {HERO}, but turned into an 80-YEAR-OLD: same round white "
                     "head now with a big white mustache, bushy white eyebrows, round glasses and a wooden cane, still in his blue hoodie and "
                     "backpack, smug relaxed face, holding a big red twin-bell alarm clock with a golden dial. Right, close-up: a blonde schoolgirl "
                     "with pigtails in a red jacket, eyes popping out, jaw dropped, sweat drops, dropping her books. Top-left comic label "
                     "\"IL A 80 ANS\" with a red arrow to the hero; top-right comic label \"13 ANS\" with a red arrow to the girl"),
    "AC_age_bebe": (f"Bright sunny classroom with a green chalkboard. Center-left, big close-up: {HERO}, but turned into a tiny BABY: same round white "
                    "head, pacifier in his mouth, wearing an oversized blue hoodie with the sleeves hanging, sitting on his school desk on a pile of "
                    "books, smug face, holding a big red twin-bell alarm clock with a golden dial. Right, close-up: a teacher with a bun and round "
                    "glasses, screaming in shock, sweat drops, dropping her coffee mug. Top comic label \"IL A 2 ANS ?!\" with a red arrow to the hero"),
    "AD_age_reveil": (f"Sunny bedroom in the morning, sun rays. Left, big close-up: {HERO} sitting in his bed, smug confident half-smile, turning the "
                      "golden wheel of a big red twin-bell alarm clock shooting magic sparkles; the dial shows 2, 13, 30, 80. Right, close-up: his mother "
                      "with a hair bun and an apron, eyes huge, sweat drops, dropping a plate of toast. A small counter label at the top right "
                      "\"ÂGE : 80\". Top-left big comic text \"QUEL ÂGE ?!\" in yellow"),
}

# 13/12 11h05 Bryan : AB/AC/AD « 10 fois moins bien » que TOI. Écarts relevés sur 4 vraies miniatures TOI en grand (vitesse, respirer,
# dormi, marcher) : héros = tête blanche ronde avec VRAIE expression (paupières mi-closes narquoises, regard de côté, sourcils), contour
# noir épais + liseré blanc autour des persos (effet sticker), sweat bleu marine à cordons bleu clair, pantalon marine, baskets bleu/blanc,
# sac marron ; persos secondaires en style ANIME brillant (grands yeux) ; cadrage serré, persos ÉNORMES, action dynamique (traits de
# vitesse, éclaboussures) ; soleil éclatant, lens flare, fond flou ; texte = 2-4 mots géants en lettres arrondies épaisses jaune/blanc
# contour noir, flottant sans boîte, flèche fine.
STYLE = ("ultra polished glossy YouTube thumbnail illustration in the exact style of the French channel TOI-Histoire: mix of western cartoon "
         "and shiny anime, very thick black outlines with a thin white sticker outline around each character, vivid saturated colors, bright "
         "sunny lighting with sun flare and soft blurred background, tight dynamic framing with huge characters filling the frame, motion lines "
         "and small yellow emphasis marks, huge rounded bold yellow title letters with a thick black outline floating without a box")
HERO = ("the hero: a boy with a big perfectly round glossy WHITE head (no skin color, no hair), drawn with thick black outline, very expressive "
        "simple face: smug half-closed eyelids, eyes looking sideways, small confident smirk; wearing a navy blue hoodie with light blue "
        "drawstrings, navy pants, blue and white sneakers and a brown backpack")
VARIANTS = {
    "AE_age_toi": (f"Bright sunny classroom with a green chalkboard and windows. Left, huge close-up: {HERO}, but with a ridiculously long fluffy "
                   "WHITE beard down to his knees, bushy white eyebrows and tiny round old-man glasses, leaning back on his school chair with his "
                   "sneakers on the desk, holding a red twin-bell alarm clock, totally relaxed and smug. Right, huge close-up: a pretty anime "
                   "classmate with long blonde pigtails, round glasses and a red cardigan school uniform, pushing up her glasses, eyes popping "
                   "out, mouth open in shock, blushing, sweat drop. Top right huge yellow text \"IL A 80 ANS ?!\" with a thin curved arrow "
                   "pointing at the hero"),
}

# 13/12 11h17 Bryan : AE « pas au niveau de TOI », recommencer jusqu'à la même qualité. On donne au modèle 2 VRAIES miniatures TOI comme
# référence de style (inputs.referenceImages) : vitesse (uwikhFykXXQ) + dormi (J_uHAtkh_FI).
REFS = ["https://i.ytimg.com/vi/uwikhFykXXQ/maxresdefault.jpg", "https://i.ytimg.com/vi/J_uHAtkh_FI/maxresdefault.jpg"]
STYLE = ("Copy EXACTLY the art style of the two reference images: same drawing style, same white round-headed hero in the same royal blue "
         "hoodie, same thick black outlines, same glossy saturated colors, same bright sunny lighting, same title font. No watermark")
# Essai 3 : AF avait le bon style mais recopiait la fille et la classe de « dormi » ; on garde le style, scène et 2e perso NOUVEAUX.
# Essai 4 : AG au bon style mais 2e perso trop petit/loin, couleurs un peu pâles, visage du héros caché par la barbe.
# Essai 5 : AH = mère au bon gros plan mais héros trop petit et décor un peu vide. Comme TOI : les DEUX persos énormes, cadrés à mi-corps.
# Essai 6 (12h36 Bryan : couleurs OK mais « on n'a pas envie de cliquer ») : chez TOI le pouvoir fait GAGNER quelque chose, avec un
# CONTRASTE chiffré en étiquettes (300 km/h / 60 km/h, 100 / 99). Ouverture de notre histoire : il a choisi 30 ans, récupère son sac
# accroché en haut du panier de basket par Enzo, qui reste en dessous.
# Essai 7 : AJ a le bon contraste mais on ne VOIT pas qu'il est grand (pas de repère de taille). Les deux en pied, côte à côte.
VARIANTS = {
    "AL_age_30": ("YouTube thumbnail, 16:9. Use the references ONLY for the art style and for the white round-headed hero; invent the scene "
                  "and the other character. Very vivid colors: deep blue sky, sun flare, sunny outdoor basketball court of a French school, "
                  "speed lines. Center-left, full body from head to sneakers: the same white round-headed hero in his royal blue hoodie, but now a "
                  "GIANT grown-up man, twice as tall as the kid next to him, TALL AND SLIM, athletic, flat stomach, long legs, broad shoulders, "
                  "hoodie that fits him well and covers his waist, smug half-closed eyes and confident smirk, casually grabbing his brown backpack "
                  "hanging at the very top of the basketball hoop with one hand, his head at the height of the hoop. Right, full body standing right "
                  "next to his knee: a cheeky little schoolboy rival with spiky red hair and a red cap, whose head only reaches the hero's belt, "
                  "looking up, eyes popping out, jaw dropped, sweat drops. Big comic labels like reference 1, bold red letters with thick white "
                  "outline: \"30 ANS\" at the top left with a small arrow pointing down at the hero's head, and \"13 ANS\" at the right "
                  "with a small arrow pointing down at the little red-haired boy's head"),
}

def post(key: str, tasks: list[dict]) -> dict:
    r = requests.post(API, json=tasks, timeout=240, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    data = r.json() if r.content else {}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"{r.status_code} {data.get('errors') or r.text[:300]}")
    return data


def main() -> None:
    key = os.environ["RUNWARE_API_KEY"]
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    for model, w, h in MODELS:
        tag = model.split(":")[0]
        for name, prompt in VARIANTS.items():
            task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model, "positivePrompt": f"{prompt}. {STYLE}",
                    "width": w, "height": h, "numberResults": 1, "outputType": "URL", "outputFormat": "PNG"}
            if globals().get("REFS"):
                task["inputs"] = {"referenceImages": REFS}
            try:
                items = post(key, [task])["data"]
            except Exception as exc:
                report.append(f"{model} {name} : ÉCHEC {exc}"); print(report[-1]); continue
            for i, it in enumerate(items):
                if not it.get("imageURL"):
                    report.append(f"{model} {name} : PAS D'IMAGE {json.dumps(it)[:400]}"); print(report[-1]); continue
                out = OUT / f"{name}_{tag}_{i}.png"
                out.write_bytes(requests.get(it["imageURL"], timeout=120).content)
                report.append(f"{model} {name} -> {out.name} (coût {it.get('cost', '?')})"); print(report[-1])
    (OUT / "rapport.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
