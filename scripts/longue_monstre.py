"""Vidéo longue « Le monstre » (demande de Bryan, 06/12 : la série Shorts passionne, P1 66 k, P3 41 k → une longue).

Idée : l'histoire complète des parties 1 à 4, approfondie (plus de scènes, de répliques, d'émotion), PUIS la suite inédite
(la nuit de Momo, Karim à 10h, la police) qui n'existe que dans la longue → le public des Shorts a une raison de cliquer.
Recette de l'analyse des 334 longues : accroche = le pire moment (3h du matin, la camionnette devant la boulangerie),
question du titre, promesse, « 8 jours plus tôt » ; chapitres nommés d'après les événements ; relance toutes les
60-90 s ; callbacks (4,20 €, le dessin PAPA, le croissant de Mme Rose, la batte) ; vrai fait glissé (le sevrage) ;
cliffhanger + question + annonce de la partie 5.
Style 2D validé (persos dessinés dans décors peints), peau beige, voix Hugo + voix des persos (balises).
Usage : python scripts/longue_monstre.py output/longue_monstre"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


OLD = lambda a="idle", **k: C("wreck", a, **k)  # noqa: E731       toi, le 1er jour (sale)
ME = lambda a="idle", **k: C("wreck_clean", a, **k)  # noqa: E731  toi, lavé et rasé
WORK = lambda a="idle", **k: C("hero_work", a, **k)  # noqa: E731  toi au chantier
MOM = lambda a="idle", **k: C("poor_mom", a, **k)  # noqa: E731
KID = lambda a="idle", **k: C("thin_girl", a, **k)  # noqa: E731
KARIM = lambda a="idle", **k: C("creditor", a, **k)  # noqa: E731
TH1 = lambda a="idle", **k: C("thug", a, **k)  # noqa: E731
TH2 = lambda a="idle", **k: C("thug2", a, **k)  # noqa: E731
POTE1 = lambda a="idle", **k: C("barfly", a, **k)  # noqa: E731
POTE2 = lambda a="idle", **k: C("barfly2", a, **k)  # noqa: E731
MOMO = lambda a="idle", **k: C("boss", a, **k)  # noqa: E731     Momo, patron du bar (costume)
ROSE = lambda a="idle", **k: C("grandma", a, **k)  # noqa: E731  Mme Rose, la boulangère
CHEF = lambda a="idle", **k: C("foreman", a, **k)  # noqa: E731
VIEUX = lambda a="idle", **k: C("old_worker", a, **k)  # noqa: E731
CAGOULE = lambda a="idle", **k: C("stranger", a, **k)  # noqa: E731
FLIC = lambda a="idle", **k: C("police", a, **k)  # noqa: E731
CASH = lambda a="idle", **k: C("cashier", a, **k)  # noqa: E731
BIG = lambda name, label="": [{"name": name, "place": "big", **({"label": label} if label else {})}]  # noqa: E731
IT = lambda name, place="ground", **k: {"name": name, "place": place, **k}  # noqa: E731

BED, KIT, LIV, BATH, ENTRY = "slum_bedroom", "slum_kitchen", "slum_living", "slum_bathroom", "slum_entry"
KITC, LIVC, SHOWER, ENTRYC = "slum_kitchen_clean", "slum_living_clean", "slum_bathroom_shower", "slum_entry_empty"
BAR, SITE, STREET, SHOP, BAKERY, BALC = "bar_front", "construction_site", "street", "grocery", "bakery", "balcony"
VAN = "car"

# compteurs d'enjeu (étiquette de coin)
L1 = "LUNDI · 4,20 €"
K7, K6, K5, K1, K0 = "KARIM : 7 JOURS · 3 000 €", "KARIM : 6 JOURS · 3 000 €", "KARIM : 5 JOURS · 2 920 €", \
    "KARIM : DEMAIN 10h · 2 332 €", "KARIM : 10h · 2 332 €"
NIGHT = "3h12 · MOMO : 1 000 €"

# (chapitre, narration, plans, mots surlignés)
scenes = [
    # ---------------- ACCROCHE : le pire moment, la nuit de Momo ----------------
    ("Mardi 3h · La camionnette",
     "Trois heures du matin. Tu es au volant d'une camionnette blanche, moteur coupé, phares éteints. Dans ton dos, "
     "deux hommes enfilent des cagoules. Le premier sort un pied-de-biche. Ils vont forcer le rideau de fer d'une "
     "boulangerie. Et toi, tu dois juste attendre. Mille euros pour attendre. Sauf que cette boulangerie… tu la "
     "connais. C'est celle de la seule personne qui t'a aidé cette semaine. Il y a huit jours, tu étais mort. "
     "Aujourd'hui, tu vis dans le corps d'un homme que sa propre fille dessine en monstre. Et si tu te réveillais "
     "dans le corps d'un monstre ? Avant la fin de cette vidéo, tu vas devoir choisir entre mille euros… et la seule "
     "chose qui te reste. Mais d'abord… huit jours plus tôt.",
     [
         S("Trois heures du matin", VAN, "medium", [ME("drive", pos="center")], mood="night", sfx=["engine"],
           camera="zoom_in", tag=NIGHT),
         S("moteur coupé", STREET, "wide", [], items=[IT("bakery_front")], mood="night", camera="pan_left", tag=NIGHT),
         S("Dans ton dos", VAN, "medium", [ME("look_around", pos="center")], mood="night", fx=["sweat"], tag=NIGHT),
         S("Le premier sort un", STREET, "insert", [], items=BIG("crowbar"), mood="night", camera="zoom_in",
           sfx=["clink"], tag=NIGHT),
         S("Ils vont forcer le", STREET, "wide", [CAGOULE("sneak", pos="left", holding="crowbar"), TH2("sneak", pos="right")],
           items=[IT("bakery_front")], mood="night", camera="pan_right", sfx=["footsteps"], tag=NIGHT),
         S("Et toi, tu dois", VAN, "closeup", [ME("tremble")], fx=["sweat"], mood="night", tag=NIGHT),
         S("Mille euros pour attendre", "black", "wide", [], big="1 000 €", sfx=["cash"]),
         S("Sauf que cette boulangerie", STREET, "wide", [ME("shock", pos="center")], items=[IT("bakery_front")],
           mood="night", camera="zoom_in", sfx=["heartbeat"], tag=NIGHT),
         S("C'est celle de la", BAKERY, "medium", [ROSE("smile", pos="center", holding="croissant")], mood="flashback"),
         S("Il y a huit jours", BED, "wide", [OLD("lie", pos="center")], mood="gloomy", camera="zoom_out"),
         S("que sa propre fille", KIT, "insert", [], items=BIG("kid_drawing"), mood="gloomy", camera="zoom_in"),
         S("Et si tu te", BED, "wide", [OLD("shock", pos="center")], mood="danger", camera="tilt_up", sfx=["whoosh"],
           label="ET SI TU TE RÉVEILLAIS / DANS LE CORPS D'UN MONSTRE ?"),
         S("entre mille euros", VAN, "medium", [ME("think", pos="center")], thought="?", mood="night", tag=NIGHT),
         S("Mais d'abord", "black", "wide", [], big="8 JOURS PLUS TÔT", sfx=["whoosh2"]),
     ], ["cagoules", "boulangerie", "dans le corps d'un monstre"]),

    # ---------------- PARTIE 1 ----------------
    ("Lundi · Le réveil",
     "Hier, tu es mort. Un accident, une seconde, puis plus rien. Et ce matin… tu ouvres les yeux. Ça sent la bière "
     "tiède et le tabac froid. Tu es allongé sur un matelas posé par terre, au milieu des canettes. Ta tête cogne. "
     "Tes mains tremblent toutes seules. Tu te lèves, tu marches jusqu'à la salle de bain, et dans le miroir fêlé… ce "
     "n'est pas toi. Un homme de quarante ans. Des yeux rouges. Une barbe sale. Une cicatrice sur le sourcil. Tu "
     "touches ton visage. Le reflet touche le sien. C'est toi, maintenant.",
     [
         S("Hier, tu es mort", BED, "wide", [OLD("lie", pos="center")], mood="flashback", sfx=["flatline"], camera="zoom_in"),
         S("Et ce matin", BED, "wide", [OLD("lie_awake", pos="center")], items=[IT("beer_cans")], mood="gloomy",
           camera="zoom_out", tag=L1),
         S("Ça sent la bière", BED, "insert", [], items=BIG("beer_can_crushed"), mood="gloomy", camera="zoom_in", tag=L1),
         S("Tu es allongé sur", BED, "wide", [OLD("lie", pos="center")], items=[IT("mattress"), IT("beer_cans")],
           mood="gloomy", camera="pan_right", tag=L1),
         S("Ta tête cogne", BED, "closeup", [OLD("pained")], fx=["sweat"], camera="shake", sfx=["heartbeat"], mood="gloomy", tag=L1),
         S("Tes mains tremblent toutes", BED, "medium", [OLD("tremble", pos="center")], mood="gloomy", tag=L1),
         S("Tu te lèves", BATH, "wide", [OLD("walk", pos="center")], mood="gloomy", camera="pan_left", tag=L1),
         S("dans le miroir fêlé", BATH, "insert", [], items=BIG("mirror_cracked"), mood="gloomy", camera="zoom_in",
           sfx=["glass"], tag=L1),
         S("Un homme de quarante", BATH, "medium", [OLD("shock")], fx=["exclamation"], mood="gloomy", tag=L1),
         S("Des yeux rouges", BATH, "extreme", [OLD("shock")], mood="gloomy", sfx=["heartbeat"], tag=L1),
         S("Tu touches ton visage", BATH, "medium", [OLD("think", pos="center")], thought="?", mood="gloomy", tag=L1),
         S("C'est toi, maintenant", BATH, "wide", [OLD("sad", pos="center")], items=[IT("mirror_cracked", "wall")],
           camera="zoom_out", mood="gloomy", tag=L1),
     ], ["tu es mort", "ce n'est pas toi", "C'est toi"]),

    ("Lundi · Elles ont peur",
     "Un bruit dans le couloir. Tu sors. Une femme est plaquée contre le mur. Elle serre une petite fille de six ans "
     "contre elle. Dès que tu fais un pas, elles reculent. Toutes les deux. La petite baisse les yeux et murmure : "
     "« [F:peur] Pardon papa… on a pas fait de bruit… on a pas fait exprès… » Papa. Tu es son papa. Et elle a peur "
     "de toi comme on a peur d'un chien enragé. Ses bras sont si fins qu'on voit ses os. Et dans le silence, le "
     "ventre de ta femme gargouille. Elle rougit, elle met la main dessus, comme si c'était une faute.",
     [
         S("Un bruit dans le", ENTRY, "wide", [OLD("look_around", pos="left")], mood="gloomy", sfx=["thud"], camera="pan_right", tag=L1),
         S("Une femme est plaquée", ENTRY, "wide", [MOM("cower", pos="right"), KID("cower", pos="right")], mood="gloomy",
           camera="zoom_in", tag=L1),
         S("Dès que tu fais", ENTRY, "wide", [OLD("walk", pos="left"), MOM("back_away", pos="right"), KID("back_away", pos="right")],
           mood="gloomy", sfx=["footsteps"], tag=L1, focus=1),
         S("La petite baisse les", ENTRY, "medium", [KID("scared")], fx=["sweat"], mood="gloomy", tag=L1),
         S("Pardon papa", ENTRY, "closeup", [KID("cry")], mood="gloomy", camera="zoom_in", tag=L1),
         S("Papa. Tu es", "black", "wide", [], big="PAPA ?"),
         S("Et elle a peur", ENTRY, "wide", [OLD("sad", pos="left"), MOM("cower", pos="right"), KID("cower", pos="right")],
           mood="gloomy", camera="zoom_out", tag=L1, focus=0),
         S("Ses bras sont si", ENTRY, "medium", [KID("shiver", pos="center")], mood="gloomy", tag=L1),
         S("le ventre de ta", ENTRY, "medium", [MOM("nervous", pos="center")], mood="gloomy", tag=L1),
         S("Elle rougit", ENTRY, "closeup", [MOM("sad")], mood="gloomy", tag=L1),
     ], ["Pardon papa", "peur", "gargouille"]),

    ("Lundi · Le frigo vide",
     "Tu ouvres le frigo. Vide. Juste six bières alignées, comme des soldats. Dans le placard, rien. Et puis, sous un "
     "torchon, tu trouves un bout de pain dur. Caché. Ta femme le gardait pour la petite… pour quand tu dormirais. "
     "Sur le frigo, une lettre rouge : dernier avertissement, l'électricité sera coupée vendredi. Tu fouilles tes "
     "poches. Quatre euros vingt. Voilà tout ce qu'il reste de ta vie. Mais quel monstre vivait dans ce corps ? Tu "
     "enfiles un vieux blouson et tu sors sans un mot. Derrière toi, tu entends ta femme souffler à la petite : "
     "« [FA:triste] Il va encore acheter ses bières… Tout va bien, mon cœur. » Et dans sa tête, une seule pensée : "
     "« [FA:triste] Demain matin, on s'en va. Même s'il faut dormir dans la rue. »",
     [
         S("Tu ouvres le frigo", KIT, "wide", [OLD("open", pos="left")], items=[IT("fridge_empty")], mood="gloomy",
           sfx=["fridge"], tag=L1),
         S("Juste six bières", KIT, "insert", [], items=BIG("beer_cans"), mood="gloomy", camera="zoom_in", tag=L1),
         S("Dans le placard", KIT, "medium", [OLD("look_around")], mood="gloomy", tag=L1),
         S("sous un torchon", KIT, "insert", [], items=BIG("towel_bread"), mood="gloomy", camera="zoom_in", tag=L1),
         S("Ta femme le gardait", ENTRY, "medium", [MOM("sad", pos="center")], mood="flashback", tag=L1),
         S("Sur le frigo", KIT, "insert", [], items=BIG("red_letter"), mood="gloomy", camera="zoom_in", sfx=["pop"], tag=L1),
         S("Tu fouilles tes poches", KIT, "medium", [OLD("think", pos="center")], mood="gloomy", tag=L1),
         S("Quatre euros vingt", KIT, "insert", [], items=BIG("coins"), mood="gloomy", sfx=["cash"], tag=L1),
         S("Voilà tout ce qu'il", "black", "wide", [], big="4,20 €"),
         S("Mais quel monstre", KIT, "wide", [OLD("sad", pos="center")], thought="?", mood="gloomy", camera="zoom_out", tag=L1),
         S("Tu enfiles un vieux", ENTRY, "wide", [OLD("walk", pos="left"), MOM("cower", pos="right")], mood="gloomy",
           sfx=["door"], tag=L1, focus=0),
         S("Il va encore acheter", ENTRY, "medium", [MOM("comfort", pos="right"), KID("sad", pos="left")], mood="gloomy", tag=L1),
         S("Demain matin, on s'en", ENTRY, "closeup", [MOM("cry")], thought="On s'en va.", mood="gloomy", tag=L1),
     ], ["Vide", "Quatre euros vingt", "on s'en va"]),

    ("Lundi · Mme Rose",
     "Dans la rue, les gens s'écartent sur ton passage. Au supermarché, tu passes devant le rayon des bières. Ton corps "
     "s'arrête tout seul. Tes mains se tendent. Tu avances. Des œufs. Deux tomates. Puis tu entres dans la petite "
     "boulangerie du coin. Derrière le comptoir, une vieille dame te regarde de haut en bas. Mme Rose. « [VF] Toi ? "
     "Ça fait des mois que t'es pas venu. D'habitude, c'est ta petite qui vient… avec des pièces qu'elle a comptées "
     "toute la semaine. » Ça te fait l'effet d'une gifle. Tu poses tes pièces. Une baguette. Et au moment de partir, "
     "elle glisse un croissant dans le sac. « [VF] Pour elle. Pas pour toi. » Il te reste un euro dix.",
     [
         S("Dans la rue", STREET, "wide", [OLD("walk", pos="center")], mood="gloomy", camera="pan_right", sfx=["footsteps"], tag=L1),
         S("Au supermarché", SHOP, "wide", [OLD("walk", pos="left")], items=[IT("shop_shelf")], mood="gloomy", tag=L1),
         S("Ton corps s'arrête", SHOP, "insert", [], items=BIG("beer_bottle"), mood="danger", camera="zoom_in",
           sfx=["heartbeat"], tag=L1),
         S("Tes mains se tendent", SHOP, "closeup", [OLD("tremble")], fx=["sweat"], camera="shake", mood="danger", tag=L1),
         S("Tu avances", SHOP, "wide", [OLD("walk", pos="center")], mood="morning", camera="pan_left", tag=L1),
         S("Des œufs", SHOP, "insert", [], items=BIG("egg_carton"), mood="morning", tag=L1),
         S("Deux tomates", SHOP, "insert", [], items=BIG("tomatoes"), mood="morning", tag=L1),
         S("Puis tu entres dans", BAKERY, "wide", [OLD("walk", pos="left"), ROSE("stern", pos="right")],
           items=[IT("bread_basket", "on_table")], mood="warm", sfx=["bell"], tag=L1, focus=1),
         S("Mme Rose", BAKERY, "medium", [ROSE("arms_crossed")], mood="warm", label="MME ROSE", tag=L1),
         S("Ça fait des mois", BAKERY, "closeup", [ROSE("stern")], mood="warm", tag=L1),
         S("avec des pièces qu'elle", BAKERY, "insert", [], items=BIG("coins"), mood="warm", tag=L1),
         S("Ça te fait l'effet", BAKERY, "medium", [OLD("sad")], mood="warm", sfx=["impact"], tag=L1),
         S("Tu poses tes pièces", BAKERY, "wide", [OLD("give", pos="left"), ROSE("idle", pos="right", holding="bread_loaf")],
           mood="warm", sfx=["cash"], tag=L1),
         S("elle glisse un croissant", BAKERY, "insert", [], items=BIG("croissant"), mood="warm", fx=["sparkle"], tag=L1),
         S("Pour elle", BAKERY, "closeup", [ROSE("stern")], mood="warm", tag=L1),
         S("Il te reste un", "black", "wide", [], big="1,10 €"),
     ], ["bières", "Mme Rose", "Pas pour toi"]),

    ("Lundi · Les œufs",
     "Tu rentres. Dans la chambre, ta femme chuchote : « [FA:peur] Vite, fais semblant de dormir. » « [F] Maman… "
     "j'ai trop faim… » « [FA:triste] Dors, mon cœur. Quand on dort, on sent plus la faim. » Elle pleure en silence. "
     "Mais dans la cuisine, une poêle grésille. Une odeur d'œufs chauds envahit tout l'appartement. La petite "
     "ouvre un œil. Puis les deux. Tu poses trois assiettes sur la table. La plus grosse pour la petite. Le croissant "
     "à côté. Et toi… tu sors sur le balcon et tu fermes la vitre. Pour qu'elles puissent manger sans avoir peur.",
     [
         S("Tu rentres", ENTRY, "wide", [OLD("walk", pos="left")], items=[IT("shopping_bag")], mood="gloomy", sfx=["door"], tag="1,10 €"),
         S("Vite, fais semblant", BED, "medium", [MOM("whisper", pos="right"), KID("lie", pos="left")], mood="night", tag="1,10 €"),
         S("Maman", BED, "closeup", [KID("lie_sad")], mood="night", tag="1,10 €"),
         S("Dors, mon cœur", BED, "medium", [MOM("comfort", pos="right"), KID("lie_sad", pos="left")], mood="night", tag="1,10 €", focus=0),
         S("Elle pleure en silence", BED, "closeup", [MOM("cry")], mood="night", tag="1,10 €"),
         S("Mais dans la cuisine", KIT, "insert", [], items=BIG("frying_pan"), mood="warm", sfx=["sizzle"], camera="zoom_in", tag="1,10 €"),
         S("Une odeur d'œufs", KIT, "wide", [OLD("cook", pos="center")], items=[IT("frying_pan", "on_table")], mood="warm",
           camera="pan_right", sfx=["sizzle"], tag="1,10 €"),
         S("La petite ouvre un", BED, "medium", [KID("surprised", pos="center")], fx=["exclamation"], mood="warm", tag="1,10 €"),
         S("Tu poses trois assiettes", KIT, "wide", [OLD("place", pos="center")], items=[IT("plate_eggs", "on_table")],
           mood="warm", sfx=["clink"], tag="1,10 €"),
         S("La plus grosse pour", KIT, "insert", [], items=BIG("plate_eggs"), mood="warm", fx=["sparkle"], tag="1,10 €"),
         S("Le croissant", KIT, "insert", [], items=BIG("croissant"), mood="warm", tag="1,10 €"),
         S("tu sors sur le", BALC, "wide", [OLD("walk", pos="center")], mood="night", camera="pan_left", tag="1,10 €"),
         S("Pour qu'elles puissent manger", BALC, "medium", [OLD("sad", pos="center")], mood="night", tag="1,10 €"),
     ], ["faim", "œufs", "sans avoir peur"]),

    ("Lundi soir · Le sac",
     "Derrière la vitre, la petite dévore. Elle mange si vite qu'elle s'étouffe à moitié. Elle garde le croissant "
     "pour la fin, elle le tient à deux mains comme un trésor. Ta femme, elle, ne mange presque pas. Elle te fixe à "
     "travers la vitre, sans comprendre. Et quand elle croit que tu ne regardes pas… elle sort un sac de sport de "
     "sous le lit. Deux pulls. Les papiers. Les chaussures de la petite. Elle part demain, à l'aube. Et toi, tu n'en "
     "sais rien.",
     [
         S("Derrière la vitre", BALC, "wide", [OLD("sad", pos="left")], mood="night", camera="zoom_in", tag="1,10 €"),
         S("la petite dévore", KIT, "closeup", [KID("eat", holding="bread_loaf")], mood="warm", tag="1,10 €"),
         S("Elle garde le croissant", KIT, "closeup", [KID("love", holding="croissant")], fx=["sparkle"], mood="warm", tag="1,10 €"),
         S("Ta femme, elle", KIT, "medium", [MOM("think", pos="center")], thought="?", mood="warm", tag="1,10 €"),
         S("Elle te fixe à", KIT, "wide", [MOM("stern", pos="right"), KID("eat", pos="left", holding="bread_loaf")], mood="gloomy", tag="1,10 €"),
         S("elle sort un sac", BED, "wide", [MOM("pack", pos="center")], items=[IT("duffel_bag")], mood="night",
           camera="pan_right", sfx=["rustle"], tag="1,10 €"),
         S("Deux pulls", BED, "insert", [], items=BIG("duffel_bag"), mood="night", camera="zoom_in", tag="1,10 €"),
         S("Elle part demain", "black", "wide", [], big="DÉPART : DEMAIN 6h"),
         S("Et toi, tu n'en", BALC, "wide", [OLD("think", pos="center")], mood="night", camera="zoom_out", tag="1,10 €"),
     ], ["dévore", "sac", "demain, à l'aube"]),

    # ---------------- PARTIE 2 ----------------
    ("Lundi nuit · Le grand ménage",
     "Il est une heure du matin. Tout le monde dort… sauf toi. Tu ramasses les canettes. Dix. Vingt. Quarante. "
     "Quarante canettes vides, dans un appartement de trente mètres carrés. Tu frottes le sol à genoux jusqu'à ce "
     "qu'il brille. Puis la douche. L'eau qui coule de toi est noire. Tu frottes jusqu'à ce qu'elle redevienne "
     "claire. Tu rases cette barbe sale. Et dans le miroir fêlé… pour la première fois, un homme normal te regarde. "
     "Sur le frigo, sous un aimant en forme de cœur, tu remarques un dessin. Un monstre noir, avec des cornes rouges, "
     "une bouteille à la main. Et en dessous, écrit au feutre : PAPA.",
     [
         S("Il est une heure", LIV, "wide", [OLD("tired", pos="center")], items=[IT("beer_cans")], mood="night",
           camera="zoom_out", tag="1h04"),
         S("Tu ramasses les canettes", LIV, "medium", [OLD("carry", pos="center", holding="trash_bag")], mood="night",
           sfx=["clink"], tag="CANETTES : 10"),
         S("Vingt", LIV, "insert", [], items=BIG("beer_cans"), mood="night", sfx=["clink"], tag="CANETTES : 20"),
         S("Quarante", LIV, "wide", [OLD("carry", pos="right", holding="trash_bag")], items=[IT("trash_bag")],
           mood="night", camera="pan_left", tag="CANETTES : 40"),
         S("Tu frottes le sol", LIVC, "wide", [OLD("push", pos="center", holding="mop")], items=[IT("mop_bucket")],
           mood="night", sfx=["scrape"], camera="pan_right", tag="2h37"),
         S("Puis la douche", SHOWER, "medium", [OLD("tired", pos="center")], sfx=["shower"], mood="night", tag="3h10"),
         S("L'eau qui coule de", SHOWER, "insert", [], items=BIG("drain_black"), mood="night", camera="zoom_in", sfx=["shower"]),
         S("Tu rases cette barbe", BATH, "insert", [], items=BIG("razor_foam"), mood="night", sfx=["scratch"]),
         S("Et dans le miroir", BATH, "medium", [ME("surprised", pos="center")], fx=["sparkle"], mood="morning",
           camera="zoom_in", sfx=["magic"]),
         S("un homme normal te", BATH, "closeup", [ME("smile")], mood="morning"),
         S("Sur le frigo", KITC, "wide", [ME("walk", pos="center")], items=[IT("fridge")], mood="night", camera="pan_left"),
         S("Un monstre noir", KITC, "insert", [], items=BIG("kid_drawing"), mood="gloomy", camera="zoom_in", sfx=["heartbeat"]),
         S("PAPA", "black", "wide", [], big="PAPA"),
     ], ["Quarante canettes", "noire", "PAPA"]),

    ("Mardi 6h · Elle pose le sac",
     "Six heures. Ta femme se lève sans bruit, son sac à la main, la petite endormie contre son épaule. Elle traverse "
     "le salon… et s'arrête net. Le sol brille. Plus une canette. Ça sent le savon. Et toi, tu dors assis sur une "
     "chaise, rasé, propre, le dessin du monstre dans la main. Elle reste là une longue minute. Puis… elle pose le "
     "sac. La petite se réveille, elle te regarde comme un inconnu, et elle demande tout bas : « [F:peur] Papa… "
     "t'es malade ? »",
     [
         S("Six heures", ENTRY, "wide", [MOM("sneak", pos="center", holding="duffel_bag")], mood="morning",
           camera="pan_right", tag="MARDI 6h"),
         S("Elle traverse le salon", LIVC, "wide", [MOM("sneak", pos="right", holding="duffel_bag")], mood="morning", tag="MARDI 6h"),
         S("et s'arrête net", LIVC, "medium", [MOM("shock")], fx=["exclamation"], mood="morning", sfx=["pop"], tag="MARDI 6h"),
         S("Le sol brille", LIVC, "wide", [], mood="morning", fx=["sparkle"], camera="zoom_out", tag="MARDI 6h"),
         S("Et toi, tu dors", LIVC, "medium", [ME("tired", pos="center")], mood="morning", tag="MARDI 6h"),
         S("le dessin du monstre", LIVC, "insert", [], items=BIG("kid_drawing"), mood="morning", tag="MARDI 6h"),
         S("Elle reste là", LIVC, "closeup", [MOM("think")], thought="?", mood="morning", tag="MARDI 6h"),
         S("elle pose le sac", LIVC, "wide", [MOM("place", pos="right"), ME("tired", pos="left")], items=[IT("duffel_bag")],
           mood="warm", sfx=["thud"], tag="MARDI 6h", focus=0),
         S("La petite se réveille", LIVC, "medium", [KID("look_around", pos="center")], mood="warm", tag="MARDI 6h"),
         S("t'es malade", LIVC, "closeup", [KID("scared")], mood="warm", camera="zoom_in", tag="MARDI 6h"),
     ], ["s'arrête net", "pose le sac", "malade"]),

    ("Mardi · La dernière tomate",
     "Au petit-déjeuner, il ne reste qu'une tomate. Une seule. Tu la coupes en rondelles… et tu pousses toute "
     "l'assiette devant la petite. Elle hésite. Elle regarde sa mère. Sa mère fait oui de la tête. Elle mange. Ton "
     "assiette à toi est vide. Ton ventre hurle. Alors, sans un mot, ta femme pousse la moitié de la sienne vers toi. "
     "C'est la première fois qu'elle te donne quelque chose. Pas par peur. Juste… comme ça.",
     [
         S("Au petit-déjeuner", KITC, "wide", [ME("idle", pos="left"), MOM("idle", pos="right"), KID("smile", pos="center")],
           mood="morning", camera="zoom_in", tag="MARDI 7h"),
         S("Une seule", KITC, "insert", [], items=BIG("tomato"), mood="morning", tag="TOMATES : 1"),
         S("Tu la coupes en", KITC, "insert", [], items=BIG("plate_tomato"), mood="warm", sfx=["crunch"], tag="TOMATES : 1"),
         S("tu pousses toute l'assiette", KITC, "medium", [ME("give", pos="left"), KID("surprised", pos="right")],
           mood="warm", tag="TOMATES : 1", focus=1),
         S("Elle hésite", KITC, "closeup", [KID("nervous")], mood="warm"),
         S("Sa mère fait oui", KITC, "medium", [MOM("smile_closed")], mood="warm"),
         S("Elle mange", KITC, "medium", [KID("eat", pos="center", holding="tomato")], mood="warm", sfx=["crunch"]),
         S("Ton assiette à toi", KITC, "insert", [], items=BIG("plate_empty"), mood="gloomy"),
         S("Alors, sans un mot", KITC, "wide", [MOM("give", pos="right"), ME("surprised", pos="left")], mood="warm",
           camera="zoom_in", focus=0),
         S("Pas par peur", KITC, "closeup", [MOM("smile_closed")], fx=["hearts"], mood="warm"),
     ], ["une tomate", "la moitié", "Pas par peur"]),

    ("Mardi · Le carnet",
     "En retournant le matelas, tu trouves un petit carnet à spirale. Les dettes du monstre. Le bar : deux cents. "
     "Un certain Fred : cinquante. Et tout en bas, souligné trois fois : Karim, trois mille euros. Mardi, dix "
     "heures. Tu regardes l'horloge. On est mardi. Il est neuf heures cinquante-huit. Dix heures pile. BOUM. BOUM. "
     "BOUM. Quelqu'un veut défoncer ta porte. Ta femme cache la petite derrière elle. Et ses yeux disent : je savais "
     "que ça ne durerait pas.",
     [
         S("En retournant le matelas", BED, "wide", [ME("push", pos="center")], items=[IT("mattress")], mood="morning", tag="MARDI 9h52"),
         S("un petit carnet", BED, "insert", [], items=BIG("debt_notebook"), mood="gloomy", camera="zoom_in", tag="MARDI 9h52"),
         S("Le bar", BED, "medium", [ME("read", pos="center", holding="debt_notebook")], mood="gloomy", tag="MARDI 9h53"),
         S("Karim, trois mille euros", "black", "wide", [], big="KARIM : 3 000 €", sfx=["impact"]),
         S("Tu regardes l'horloge", BED, "insert", [], items=BIG("clock"), mood="gloomy", sfx=["tick"], tag="MARDI 9h58"),
         S("On est mardi", BED, "closeup", [ME("shock")], fx=["sweat"], mood="gloomy", tag="MARDI 9h58"),
         S("Dix heures pile", ENTRY, "wide", [], items=[IT("door", "wall")], mood="danger", camera="shake",
           sfx=["pound"], tag="MARDI 10h00"),
         S("Quelqu'un veut défoncer ta", ENTRY, "medium", [ME("shock", pos="center")], camera="shake", mood="danger",
           sfx=["pound"], tag="MARDI 10h00"),
         S("Ta femme cache la", ENTRY, "wide", [MOM("shield", pos="right"), KID("cower", pos="right"), ME("nervous", pos="left")],
           mood="danger", tag="MARDI 10h00", focus=1),
         S("je savais que ça", ENTRY, "closeup", [MOM("sad")], mood="danger", tag="MARDI 10h00"),
     ], ["Karim", "trois mille", "BOUM"]),

    # ---------------- PARTIE 3 ----------------
    ("Mardi 10h · Karim",
     "Tu ouvres. Trois hommes. Le plus grand tient une batte de baseball, entourée de scotch noir. Karim entre sans "
     "demander : « [H] Alors, le monstre… mes trois mille ? » Puis il s'arrête. Il regarde le sol qui brille. Les "
     "canettes qui ont disparu. Ton visage rasé. Il fronce les sourcils, comme s'il s'était trompé de porte. Avant, "
     "ce corps aurait hurlé, frappé, tout cassé. Toi, tu te mets devant ta femme et ta fille. Et tu dis, calmement : "
     "« Je n'ai pas l'argent. Mais je te rendrai tout. Jusqu'au dernier euro. »",
     [
         S("Tu ouvres", ENTRY, "wide", [ME("open", pos="left"), KARIM("stern", pos="right"), TH1("arms_crossed", pos="right"),
                                         TH2("arms_crossed", pos="right")], mood="danger", sfx=["door"], tag=K7, focus=1),
         S("Le plus grand tient", ENTRY, "medium", [KARIM("stern", holding="baseball_bat")], mood="danger", camera="zoom_in", tag=K7),
         S("Karim entre sans demander", ENTRY, "wide", [KARIM("walk", pos="center", holding="baseball_bat"), ME("back_away", pos="left")],
           mood="danger", sfx=["footsteps"], tag=K7, focus=0),
         S("Alors, le monstre", ENTRY, "closeup", [KARIM("grin", holding="baseball_bat")], mood="danger", tag=K7),
         S("Puis il s'arrête", LIVC, "medium", [KARIM("surprised", holding="baseball_bat")], fx=["exclamation"], mood="morning", tag=K7),
         S("Il regarde le sol", LIVC, "wide", [KARIM("look_around", pos="center")], fx=["sparkle"], mood="morning",
           camera="pan_right", tag=K7),
         S("Il fronce les sourcils", LIVC, "closeup", [KARIM("think")], thought="?", mood="morning", tag=K7),
         S("Avant, ce corps aurait", LIV, "wide", [OLD("angry", pos="center")], mood="danger", fx=["explosion"], sfx=["glass"]),
         S("Toi, tu te mets", ENTRY, "wide", [ME("shield", pos="center"), MOM("cower", pos="right"), KID("cower", pos="right"),
                                               KARIM("stern", pos="left", holding="baseball_bat")], mood="danger", tag=K7, focus=0),
         S("Je n'ai pas l'argent", ENTRY, "medium", [ME("strong")], camera="zoom_in", mood="danger", tag=K7),
         S("Jusqu'au dernier euro", ENTRY, "closeup", [ME("stern")], mood="danger", tag=K7),
     ], ["batte", "mes trois mille", "Jusqu'au dernier euro"]),

    ("Mardi 10h · La batte",
     "Karim lève la batte. Ta femme crie. La batte fend l'air… et s'arrête à un centimètre de ton visage. Tu ne "
     "bouges pas. Tu ne fermes même pas les yeux. Et là, tu remarques un détail. À son poignet pend un porte-clés. "
     "Une petite photo plastifiée : une fillette avec des couettes. Écrit dessous : Nour, six ans. Le même âge que "
     "ta fille. Karim te fixe longtemps. Puis : « [H] Sept jours. Pas un de plus. Mardi prochain, dix heures. » Il "
     "frappe la batte contre la porte, si fort que le bois se fend… et il s'en va. La porte claque. Silence. Et la "
     "petite sort de derrière sa mère, s'approche de toi… et prend ta main.",
     [
         S("Karim lève la batte", ENTRY, "wide", [KARIM("angry", pos="left", holding="baseball_bat"), ME("strong", pos="right")],
           mood="danger", camera="shake", sfx=["whoosh"], tag=K7),
         S("Ta femme crie", ENTRY, "medium", [MOM("panic")], mood="danger", tag=K7),
         S("et s'arrête à un", ENTRY, "extreme", [ME("strong")], items=[IT("baseball_bat", "hand")], mood="danger",
           sfx=["impact"], tag=K7),
         S("Tu ne bouges pas", ENTRY, "closeup", [ME("stern")], mood="danger", sfx=["heartbeat"], tag=K7),
         S("tu remarques un détail", ENTRY, "medium", [KARIM("stern", holding="baseball_bat")], mood="danger", tag=K7),
         S("Une petite photo plastifiée", ENTRY, "insert", [], items=BIG("keychain_photo"), mood="warm", camera="zoom_in", tag=K7),
         S("Le même âge que", ENTRY, "medium", [KID("cower", pos="center")], mood="danger", tag=K7),
         S("Karim te fixe longtemps", ENTRY, "closeup", [KARIM("think")], mood="danger", tag=K7),
         S("Sept jours", "black", "wide", [], big="7 JOURS", sfx=["tick"]),
         S("Mardi prochain", ENTRY, "closeup", [KARIM("angry", holding="baseball_bat")], mood="danger", tag=K7),
         S("Il frappe la batte", ENTRY, "wide", [KARIM("angry", pos="center", holding="baseball_bat")], camera="shake",
           sfx=["impact", "crack"], mood="danger", tag=K7),
         S("La porte claque", ENTRYC, "wide", [], mood="gloomy", sfx=["door"], tag=K7),
         S("Et la petite sort", ENTRY, "wide", [KID("walk", pos="right"), ME("idle", pos="left"), MOM("shock", pos="right")],
           mood="warm", tag=K7, focus=0),
         S("et prend ta main", ENTRY, "medium", [KID("hold_hands_walk", pos="right"), ME("cry", pos="left")], fx=["hearts"],
           mood="warm", tag=K7),
     ], ["un centimètre", "Nour, six ans", "prend ta main"]),

    ("Mercredi · Le chantier",
     "Le lendemain, cinq heures du matin. Il fait trois degrés. Tu fais la queue avec les journaliers devant un "
     "chantier, les mains dans les poches. Le chef passe devant la file, montre trois hommes du doigt… puis toi. "
     "« [H] Toi, le costaud. Les sacs de ciment. » Trente-cinq kilos le sac. Cent sacs à monter au troisième étage. "
     "Au dixième, tes jambes brûlent. Au trentième, tu vomis derrière une bétonnière. Au cinquantième, ce corps "
     "détruit par l'alcool lâche… et tu tombes à genoux dans la poussière. Le chef crie. Toi, tu te relèves. Et tu "
     "reprends un sac.",
     [
         S("Le lendemain", SITE, "wide", [WORK("shiver", pos="center")], mood="morning", camera="pan_right", tag="MERCREDI 5h · 3 °C"),
         S("Tu fais la queue", SITE, "wide", [WORK("shiver", pos="left"), C("worker", "idle", pos="center"),
                                                VIEUX("idle", pos="right")], mood="morning", tag="MERCREDI 5h · 3 °C", focus=0),
         S("Le chef passe devant", SITE, "medium", [CHEF("point", pos="center")], mood="morning", tag="MERCREDI 5h"),
         S("Toi, le costaud", SITE, "closeup", [CHEF("stern")], mood="morning", tag="MERCREDI 5h"),
         S("Trente-cinq kilos", SITE, "insert", [], items=BIG("cement_bag"), mood="morning", sfx=["thud"], tag="SACS : 0 / 100"),
         S("Cent sacs à monter", SITE, "wide", [WORK("carry", pos="center", holding="cement_bag")], items=[IT("cement_pile")],
           mood="morning", camera="tilt_up", sfx=["footsteps"], tag="SACS : 1 / 100"),
         S("Au dixième", SITE, "medium", [WORK("pained", holding="cement_bag")], fx=["sweat"], mood="day", tag="SACS : 10 / 100"),
         S("Au trentième", SITE, "wide", [WORK("tired", pos="right")], mood="day", camera="pan_left", tag="SACS : 30 / 100"),
         S("Au cinquantième", SITE, "medium", [WORK("fall", pos="center")], camera="shake", sfx=["thud"], mood="sunset", tag="SACS : 50 / 100"),
         S("tu tombes à genoux", SITE, "closeup", [WORK("pained")], fx=["sweat"], mood="sunset", tag="SACS : 50 / 100"),
         S("Le chef crie", SITE, "medium", [CHEF("angry")], mood="sunset", tag="SACS : 50 / 100"),
         S("Toi, tu te relèves", SITE, "wide", [WORK("strong", pos="center")], mood="sunset", camera="tilt_up", sfx=["rise"], tag="SACS : 51 / 100"),
         S("Et tu reprends un", SITE, "wide", [WORK("carry", pos="right", holding="cement_bag")], items=[IT("cement_pile")],
           mood="sunset", camera="pan_left", tag="SACS : 52 / 100"),
     ], ["cinq heures", "Trente-cinq kilos", "tu te relèves"]),

    ("Mercredi soir · La brioche",
     "Le soir, tes mains sont en sang. Un vieux collègue s'assoit à côté de toi et te tend sa gourde : « [V] Tiens "
     "bon, mon grand. Les premiers jours, c'est l'enfer. Après, c'est juste dur. » Le chef te paye en liquide. "
     "Quatre-vingts euros. Sur le chemin, tu passes devant la boulangerie de Mme Rose. Tu entres. Deux euros. Une "
     "petite brioche dorée. Mme Rose te regarde tes mains, longtemps. « [VF] T'as changé, toi. » À la maison, la "
     "petite regarde la brioche comme un trésor. Elle la coupe en deux… et tend le plus gros morceau à sa mère. Ta "
     "femme, elle, regarde tes mains. Sans un mot, elle remplit une bassine d'eau tiède, et elle les lave, "
     "doucement. Pour la première fois… elle n'a plus peur de toi.",
     [
         S("Le soir, tes mains", SITE, "insert", [], items=BIG("hands_blood"), mood="sunset", camera="zoom_in", tag=K6),
         S("Un vieux collègue", SITE, "wide", [VIEUX("give", pos="right", holding="canteen"), WORK("tired", pos="left")],
           mood="sunset", tag=K6, focus=1),
         S("Tiens bon, mon grand", SITE, "closeup", [VIEUX("smile")], mood="sunset", tag=K6),
         S("Le chef te paye", SITE, "medium", [CHEF("give", pos="right", holding="money_80"), WORK("idle", pos="left")],
           mood="sunset", sfx=["cash"], tag=K6),
         S("Quatre-vingts euros", SITE, "insert", [], items=BIG("money_80"), mood="sunset", fx=["sparkle"], tag="+ 80 €"),
         S("Sur le chemin", STREET, "wide", [WORK("walk", pos="center")], mood="sunset", camera="pan_right", sfx=["footsteps"], tag=K6),
         S("Tu entres", BAKERY, "wide", [WORK("walk", pos="left"), ROSE("idle", pos="right")], mood="warm", sfx=["bell"], tag=K6),
         S("Une petite brioche dorée", BAKERY, "insert", [], items=BIG("brioche"), mood="warm", fx=["sparkle"], tag=K6),
         S("Mme Rose te regarde", BAKERY, "medium", [ROSE("think")], mood="warm", tag=K6),
         S("T'as changé, toi", BAKERY, "closeup", [ROSE("smile")], mood="warm", tag=K6),
         S("À la maison", KITC, "medium", [KID("love", holding="brioche")], fx=["sparkle"], mood="warm", tag=K6),
         S("Elle la coupe en", KITC, "wide", [KID("give", pos="left", holding="brioche"), MOM("surprised", pos="right")],
           mood="warm", tag=K6, focus=0),
         S("Ta femme, elle, regarde", KITC, "insert", [], items=BIG("hands_blood"), mood="warm", tag=K6),
         S("elle remplit une bassine", KITC, "wide", [MOM("comfort", pos="right"), ME("tired", pos="left")],
           items=[IT("water_basin", "on_table")], mood="warm", sfx=["splash"], tag=K6),
         S("elle n'a plus peur", KITC, "closeup", [MOM("smile_closed")], fx=["hearts"], mood="warm", tag=K6),
     ], ["mains sont en sang", "T'as changé", "plus peur de toi"]),

    # ---------------- PARTIE 4 ----------------
    ("Jeudi · Chez Momo",
     "Jeudi soir. En rentrant du chantier, tu passes devant le bar du quartier : Chez Momo. Sur la terrasse, les "
     "anciens potes du monstre lèvent leurs verres : « [H] Hé ! Le revoilà ! Ta tournée, comme d'hab ! » Un verre "
     "plein t'attend déjà sur la table. Et ton corps… hurle. Ce que tu vis a un nom : le sevrage. Après des années "
     "d'alcool, le corps réclame sa dose. Les mains qui tremblent, les sueurs, le cœur qui cogne. Les médecins "
     "disent qu'il ne faut jamais l'affronter seul. Toi, tu es seul. Derrière le comptoir, Momo, le patron, en "
     "chemise noire, essuie un verre sans te quitter des yeux. Et il sourit.",
     [
         S("Jeudi soir", STREET, "wide", [WORK("walk", pos="center")], mood="sunset", camera="pan_right", sfx=["footsteps"], tag=K5),
         S("Chez Momo", BAR, "wide", [POTE1("laugh", pos="left", holding="beer_glass"), POTE2("cheer", pos="right", holding="beer_glass")],
           mood="night", camera="zoom_in", tag=K5),
         S("Le revoilà", BAR, "medium", [POTE1("wave", holding="beer_glass")], mood="night", tag=K5),
         S("Un verre plein", BAR, "insert", [], items=BIG("beer_glass"), mood="night", camera="zoom_in", fx=["sparkle"], tag=K5),
         S("Et ton corps", BAR, "closeup", [WORK("tremble")], fx=["sweat"], camera="shake", mood="danger", sfx=["heartbeat"], tag=K5),
         S("Ce que tu vis", "black", "wide", [], big="LE SEVRAGE"),
         S("Après des années", BAR, "medium", [WORK("pained", pos="center")], mood="danger", tag=K5),
         S("Les mains qui tremblent", BAR, "insert", [], items=BIG("hands_blood"), mood="danger", camera="shake", tag=K5),
         S("Les médecins disent", BAR, "wide", [WORK("tremble", pos="center")], mood="night", camera="zoom_out", tag=K5),
         S("Derrière le comptoir", BAR, "medium", [MOMO("idle", pos="center", holding="glass")], mood="night", label="MOMO", tag=K5),
         S("Et il sourit", BAR, "closeup", [MOMO("grin")], mood="night", tag=K5),
     ], ["Chez Momo", "le sevrage", "il sourit"]),

    ("Jeudi · Le verre",
     "Tu prends le verre. Il touche tes lèvres. L'odeur. Ton corps tremble de partout. Juste une gorgée. Une seule. "
     "Et dans la mousse… tu revois le dessin. Le monstre noir. Les cornes rouges. PAPA. Tu reposes le verre. Non. "
     "Ils éclatent de rire : « [H] Alors le monstre, t'es devenu une fillette ? » Tu ne réponds rien. Tu rentres à "
     "pied, sous la pluie. Derrière la porte, la petite t'attendait, en pyjama. Elle te serre fort… elle renifle ton "
     "blouson… et elle murmure : « [F] Tu sens pas la bière, papa. »",
     [
         S("Tu prends le verre", BAR, "medium", [WORK("drink", holding="beer_glass")], fx=["sweat"], camera="zoom_in", mood="night", tag=K5),
         S("Ton corps tremble", BAR, "closeup", [WORK("tremble", holding="beer_glass")], fx=["sweat"], camera="shake", mood="danger", tag=K5),
         S("Juste une gorgée", "black", "wide", [], big="JUSTE UNE GORGÉE", sfx=["heartbeat"]),
         S("Et dans la mousse", BAR, "insert", [], items=BIG("beer_glass"), mood="night", camera="zoom_in", tag=K5),
         S("tu revois le dessin", KITC, "insert", [], items=BIG("kid_drawing"), mood="flashback", camera="zoom_in", sfx=["whoosh"]),
         S("Tu reposes le verre", BAR, "wide", [WORK("place", pos="left"), POTE1("shock", pos="center"), POTE2("shock", pos="right")],
           mood="night", sfx=["clink"], tag=K5, focus=0),
         S("Non", BAR, "medium", [WORK("strong")], camera="zoom_in", mood="night", tag=K5),
         S("Ils éclatent de rire", BAR, "wide", [POTE1("laugh", pos="left", holding="beer_glass"), POTE2("point", pos="right", holding="beer_glass")],
           mood="night", sfx=["laugh"], tag=K5),
         S("Tu ne réponds rien", STREET, "wide", [WORK("walk", pos="center")], fx=["rain"], sfx=["rain_amb"], mood="night",
           camera="pan_left", tag=K5),
         S("Derrière la porte", ENTRYC, "wide", [KID("walk", pos="right"), ME("idle", pos="left")], mood="warm", sfx=["door"], tag=K5, focus=0),
         S("Elle te serre fort", ENTRYC, "medium", [KID("hug", pos="right"), ME("cry", pos="left")], fx=["hearts"], mood="warm", tag=K5),
         S("Tu sens pas la", ENTRYC, "closeup", [KID("love")], fx=["sparkle"], mood="warm", camera="zoom_in", tag=K5),
     ], ["Juste une gorgée", "Non", "pas la bière"]),

    ("Vendredi à lundi · Les mains en sang",
     "Vendredi. Samedi. Dimanche. Lundi. Le chantier à l'aube. Les sacs de ciment. Les mains qui ne cicatrisent "
     "plus. Le soir, tu tombes de sommeil à table, la fourchette à la main. Et la petite pose une couverture sur tes "
     "épaules. Lundi soir, tu vides tes poches sur la table et tu comptes. Tout. Pièce par pièce. Quatre cent "
     "soixante-huit euros. Il en manque deux mille cinq cent trente-deux. Et Karim revient demain.",
     [
         S("Vendredi", SITE, "wide", [WORK("carry", pos="center", holding="cement_bag")], mood="morning", camera="pan_right",
           sfx=["thud"], tag="KARIM : 4 JOURS"),
         S("Samedi", SITE, "wide", [WORK("carry", pos="left", holding="cement_bag")], items=[IT("cement_pile")], mood="day",
           camera="pan_left", tag="KARIM : 3 JOURS"),
         S("Dimanche", SITE, "medium", [WORK("tired", pos="center")], fx=["sweat"], mood="sunset", tag="KARIM : 2 JOURS"),
         S("Les mains qui ne", SITE, "insert", [], items=BIG("hands_blood"), mood="sunset", camera="zoom_in", tag="KARIM : 2 JOURS"),
         S("Le soir, tu tombes", KITC, "medium", [ME("tired", pos="center")], mood="night", tag="KARIM : 2 JOURS"),
         S("Et la petite pose", KITC, "wide", [KID("give", pos="right", holding="blanket"), ME("tired", pos="left")],
           mood="warm", fx=["hearts"], tag="KARIM : 2 JOURS", focus=0),
         S("Lundi soir", KITC, "medium", [ME("think", pos="center")], items=[IT("coins", "on_table")], mood="gloomy", tag=K1),
         S("Pièce par pièce", KITC, "insert", [], items=BIG("coins"), mood="gloomy", sfx=["cash"], tag=K1),
         S("Quatre cent soixante-huit", "black", "wide", [], big="468 €", sfx=["tick"]),
         S("Il en manque deux", KITC, "closeup", [ME("facepalm")], fx=["sweat"], mood="gloomy", tag=K1),
         S("Et Karim revient demain", ENTRY, "medium", [KARIM("angry", pos="center", holding="baseball_bat")], mood="flashback",
           camera="shake", tag=K1),
     ], ["Les mains", "468", "demain"]),

    ("Lundi soir · L'enveloppe",
     "Ta femme s'approche. Elle sort de son soutien-gorge une enveloppe pliée en quatre, usée, presque déchirée. Elle "
     "la pose devant toi. Ses économies. Cachées pendant des années… cachées de toi. « [FA:triste] Deux cents euros. "
     "C'est tout ce que j'ai. C'était pour partir. Mais je préfère… qu'il ne te fasse pas de mal. » Elle dit « te ». "
     "Pas « nous ». Toi. Six cent soixante-huit euros. Il en manque toujours deux mille trois cent trente-deux. Et "
     "demain, à dix heures… Karim revient avec sa batte.",
     [
         S("Ta femme s'approche", KITC, "wide", [MOM("walk", pos="right"), ME("sad", pos="left")], mood="warm", tag=K1, focus=0),
         S("une enveloppe pliée", KITC, "insert", [], items=BIG("envelope"), mood="warm", camera="zoom_in", tag=K1),
         S("Elle la pose devant", KITC, "medium", [MOM("give", pos="center", holding="envelope")], mood="warm", tag=K1),
         S("Ses économies", KITC, "closeup", [ME("shock")], fx=["exclamation"], mood="warm", tag=K1),
         S("Deux cents euros", KITC, "medium", [MOM("cry")], mood="warm", tag="+ 200 €"),
         S("Mais je préfère", KITC, "wide", [MOM("comfort", pos="right"), ME("cry", pos="left")], fx=["hearts"], mood="warm", tag=K1, focus=0),
         S("Pas « nous »", KITC, "closeup", [MOM("smile_closed")], mood="warm", tag=K1),
         S("Six cent soixante-huit", "black", "wide", [], big="668 €"),
         S("Il en manque toujours", "black", "wide", [], big="- 2 332 €", sfx=["tick"]),
         S("demain, à dix heures", KITC, "wide", [ME("think", pos="center")], items=[IT("clock", "wall")], mood="night",
           camera="zoom_out", sfx=["tick"], tag=K1),
     ], ["enveloppe", "Deux cents euros", "deux mille trois cent trente-deux"]),

    ("Minuit · L'offre de Momo",
     "Minuit. Tout le monde dort. Ton téléphone vibre sur la table. Un numéro que tu connais par cœur… enfin, que ce "
     "corps connaît. Momo. « [V] Je t'ai vu refuser le verre jeudi. T'as changé, hein ? Moi aussi, j'ai changé d'avis "
     "sur toi. J'ai un boulot. Mille euros. Une seule nuit. Tu conduis une camionnette, tu attends dans la rue, tu "
     "regardes rien. Pas de questions. » Mille euros. Avec les six cent soixante-huit, Karim aurait presque tout. Tu "
     "regardes la porte de la chambre. Ta fille dort avec le reste de la brioche sous l'oreiller. Tu te dis : juste "
     "conduire. Juste une nuit. Et tu réponds : « D'accord. »",
     [
         S("Minuit", BED, "wide", [MOM("sleep", pos="right"), KID("sleep", pos="right")], mood="night", camera="pan_left", tag="MINUIT"),
         S("Ton téléphone vibre", KITC, "insert", [], items=BIG("phone"), sfx=["vibrate"], camera="zoom_in", mood="night", tag="MINUIT"),
         S("Momo", BAR, "medium", [MOMO("phone", pos="center")], mood="night", label="MOMO", tag="MINUIT"),
         S("Je t'ai vu refuser", BAR, "closeup", [MOMO("grin")], mood="night", tag="MINUIT"),
         S("J'ai un boulot", BAR, "wide", [MOMO("phone", pos="center")], mood="night", camera="zoom_in", tag="MINUIT"),
         S("Mille euros", "black", "wide", [], big="1 000 €", sfx=["cash"]),
         S("Tu conduis une camionnette", VAN, "medium", [ME("drive", pos="center")], mood="night", camera="pan_right", tag="MINUIT"),
         S("Pas de questions", BAR, "closeup", [MOMO("whisper")], mood="night", tag="MINUIT"),
         S("Avec les six cent", KITC, "medium", [ME("think", holding="phone")], thought="1 668 €", mood="night", tag="MINUIT"),
         S("Tu regardes la porte", BED, "wide", [MOM("sleep", pos="right"), KID("sleep", pos="right")], mood="night", camera="zoom_in", tag="MINUIT"),
         S("Tu te dis", KITC, "closeup", [ME("nervous")], fx=["sweat"], mood="night", tag="MINUIT"),
         S("Et tu réponds", KITC, "wide", [ME("phone", pos="center")], mood="danger", camera="zoom_out", sfx=["heartbeat"], tag="MINUIT"),
     ], ["Mille euros", "Pas de questions", "D'accord"]),

    # ---------------- LA SUITE INÉDITE ----------------
    ("Mardi 3h · La boulangerie",
     "Trois heures du matin. Tu es au volant. Les deux hommes de Momo enfilent leurs cagoules. Le premier sort un "
     "pied-de-biche, ils traversent la rue… et tu lis l'enseigne. Boulangerie Rose. Ta gorge se serre. À l'étage, "
     "derrière une petite fenêtre, une veilleuse est allumée. Mme Rose dort là-haut. La femme qui a glissé un "
     "croissant dans ton sac. « Pour elle. Pas pour toi. » Le pied-de-biche s'enfonce sous le rideau de fer. Un "
     "grincement. Tu as mille euros à portée de main… et une seconde pour décider.",
     [
         S("Trois heures du matin", VAN, "medium", [ME("drive", pos="center")], mood="night", sfx=["engine"], tag=NIGHT),
         S("Les deux hommes de", VAN, "wide", [ME("nervous", pos="left"), CAGOULE("sneak", pos="right")], mood="night", tag=NIGHT, focus=0),
         S("Le premier sort un", STREET, "insert", [], items=BIG("crowbar"), mood="night", sfx=["clink"], tag=NIGHT),
         S("ils traversent la rue", STREET, "wide", [CAGOULE("sneak", pos="left", holding="crowbar"), TH2("sneak", pos="center")],
           mood="night", camera="pan_right", sfx=["footsteps"], tag=NIGHT),
         S("Boulangerie Rose", STREET, "wide", [], items=[IT("bakery_front")], mood="night", camera="tilt_up", tag=NIGHT),
         S("Ta gorge se serre", VAN, "closeup", [ME("shock")], fx=["sweat"], mood="night", sfx=["heartbeat"], tag=NIGHT),
         S("À l'étage", STREET, "wide", [], items=[IT("bakery_front")], mood="night", camera="zoom_in", tag=NIGHT),
         S("Mme Rose dort là-haut", STREET, "wide", [], items=[IT("bakery_front")], mood="lamp", camera="tilt_up", tag=NIGHT),
         S("La femme qui a", BAKERY, "insert", [], items=BIG("croissant"), mood="flashback", tag=NIGHT),
         S("Pour elle", BAKERY, "closeup", [ROSE("stern")], mood="flashback"),
         S("Le pied-de-biche s'enfonce", STREET, "medium", [CAGOULE("push", pos="center", holding="crowbar")],
           items=[IT("bakery_front")], mood="night", sfx=["scrape"], camera="shake", tag=NIGHT),
         S("Tu as mille euros", "black", "wide", [], big="1 000 €  OU  ?", sfx=["heartbeat"]),
     ], ["Boulangerie Rose", "Pour elle", "une seconde"]),

    ("Mardi 3h · Les phares",
     "Tu allumes les phares. Plein feu, droit sur la vitrine. Et tu écrases le klaxon. Un long cri de klaxon qui "
     "déchire la nuit. Les cagoules se figent dans la lumière. Une fenêtre s'allume. Puis une autre. Un chien aboie. "
     "Les deux hommes lâchent le pied-de-biche et s'enfuient en courant, en hurlant : « [H] T'es mort, le monstre ! "
     "T'es mort ! » Tu laisses les clés sur le contact. Tu rentres à pied, dans la nuit froide. Et ton téléphone "
     "vibre. Un message de Momo : « Tu viens de perdre mille euros. Et tu viens de te faire un ennemi. »",
     [
         S("Tu allumes les phares", VAN, "medium", [ME("strong", pos="center")], mood="night", camera="zoom_in", fx=["sparkle"], tag=NIGHT),
         S("Plein feu", STREET, "wide", [CAGOULE("shock", pos="left", holding="crowbar"), TH2("shock", pos="right")],
           items=[IT("bakery_front")], mood="lamp", camera="shake", tag=NIGHT),
         S("Et tu écrases le", VAN, "closeup", [ME("angry")], sfx=["horn"], camera="shake", mood="night", tag=NIGHT),
         S("Un long cri de", STREET, "wide", [CAGOULE("cower", pos="left", holding="crowbar"), TH2("cower", pos="right")], items=[IT("bakery_front")], sfx=["horn"], mood="lamp", camera="shake", tag=NIGHT),
         S("Une fenêtre s'allume", STREET, "wide", [], items=[IT("bakery_front")], mood="lamp", camera="tilt_up", tag=NIGHT),
         S("Un chien aboie", STREET, "wide", [], items=[IT("bakery_front")], mood="lamp", camera="zoom_out", sfx=["growl"], tag=NIGHT),
         S("Les deux hommes lâchent", STREET, "wide", [CAGOULE("run", pos="left"), TH2("run", pos="right")], mood="night",
           sfx=["run"], camera="pan_left", tag=NIGHT),
         S("T'es mort, le monstre", STREET, "medium", [TH2("angry", pos="center")], camera="shake", mood="danger", tag=NIGHT),
         S("Tu laisses les clés", VAN, "insert", [], items=BIG("key"), mood="night", sfx=["clink"], tag="MOMO : 0 €"),
         S("Tu rentres à pied", STREET, "wide", [ME("walk", pos="center")], mood="night", camera="pan_right", sfx=["footsteps"], tag="MOMO : 0 €"),
         S("Et ton téléphone vibre", STREET, "insert", [], items=BIG("phone"), sfx=["vibrate"], mood="night", tag="MOMO : 0 €"),
         S("tu viens de te", "black", "wide", [], big="UN ENNEMI", sfx=["impact"]),
     ], ["les phares", "T'es mort", "un ennemi"]),

    ("Mardi 10h · Karim",
     "Dix heures pile. BOUM. BOUM. BOUM. Tu ouvres. Karim. La batte. Tu poses l'argent sur la table : six cent "
     "soixante-huit euros, en pièces et en billets froissés. Il compte. Lentement. « [H] Il manque deux mille trois "
     "cent trente-deux. » Il lève la batte. Et là, la petite se glisse entre vous deux. Elle tend une feuille à "
     "Karim. Un nouveau dessin. Un papa qui sourit, sans cornes, qui tient la main d'une maman et d'une petite fille. "
     "Avec un grand soleil. Et toujours écrit : PAPA. « [F] C'est plus un monstre. Tu peux pas lui faire mal. »",
     [
         S("Dix heures pile", ENTRYC, "wide", [], items=[IT("door", "wall")], mood="danger", camera="shake", sfx=["pound"], tag=K0),
         S("Tu ouvres", ENTRYC, "wide", [ME("open", pos="left"), KARIM("stern", pos="right", holding="baseball_bat"),
                                           TH1("arms_crossed", pos="right")], mood="danger", sfx=["door"], tag=K0, focus=1),
         S("Tu poses l'argent", KITC, "insert", [], items=BIG("coins"), mood="gloomy", sfx=["cash"], tag="668 €"),
         S("Il compte", KITC, "medium", [KARIM("think", pos="center")], mood="gloomy", sfx=["tick"], tag="668 €"),
         S("Il manque deux mille", KITC, "closeup", [KARIM("stern")], mood="danger", tag="- 2 332 €"),
         S("Il lève la batte", KITC, "wide", [KARIM("angry", pos="right", holding="baseball_bat"), ME("strong", pos="left")],
           mood="danger", camera="shake", sfx=["whoosh"], tag=K0),
         S("la petite se glisse", KITC, "wide", [KID("shield", pos="center"), KARIM("surprised", pos="right", holding="baseball_bat"),
                                                  ME("shock", pos="left")], mood="danger", fx=["exclamation"], tag=K0, focus=0),
         S("Elle tend une feuille", KITC, "medium", [KID("give", pos="center", holding="kid_drawing_papa")], mood="warm", tag=K0),
         S("Un nouveau dessin", KITC, "insert", [], items=BIG("kid_drawing_papa"), mood="warm", fx=["sparkle"], camera="zoom_in", sfx=["magic"]),
         S("Avec un grand soleil", KITC, "insert", [], items=BIG("kid_drawing_papa"), mood="hope"),
         S("C'est plus un monstre", KITC, "closeup", [KID("strong")], mood="warm", camera="zoom_in", tag=K0),
     ], ["Il manque", "nouveau dessin", "C'est plus un monstre"]),

    ("Mardi 10h · Nour",
     "Karim regarde le dessin. Longtemps. Son porte-clés se balance au bout de son poignet. Nour, six ans. Sa "
     "mâchoire se serre. Il baisse la batte. Il prend les six cent soixante-huit euros… et il garde le dessin une "
     "seconde de trop avant de le rendre. « [H] Ma fille aussi, elle me dessinait. Avant. Un mois. Pour le reste. "
     "Pas un jour de plus. » Et il part, sans frapper la porte cette fois. Ta femme éclate en sanglots. La petite "
     "saute dans tes bras. Pour la première fois depuis ton réveil, tu respires.",
     [
         S("Karim regarde le dessin", KITC, "medium", [KARIM("think", holding="kid_drawing_papa")], mood="warm", tag=K0),
         S("Son porte-clés se balance", KITC, "insert", [], items=BIG("keychain_photo"), mood="warm", camera="zoom_in", tag=K0),
         S("Sa mâchoire se serre", KITC, "closeup", [KARIM("sad")], mood="warm", tag=K0),
         S("Il baisse la batte", KITC, "wide", [KARIM("idle", pos="right", holding="baseball_bat"), KID("idle", pos="center"),
                                                 ME("surprised", pos="left")], mood="warm", sfx=["thud"], tag=K0),
         S("Il prend les six", KITC, "insert", [], items=BIG("money_80"), mood="warm", sfx=["cash"], tag="- 668 €"),
         S("Ma fille aussi", KITC, "closeup", [KARIM("sad")], mood="warm", tag="RESTE : 2 332 €"),
         S("Un mois", "black", "wide", [], big="1 MOIS", sfx=["tick"]),
         S("Et il part", ENTRYC, "wide", [KARIM("walk", pos="right")], mood="warm", camera="pan_right", tag="KARIM : 30 JOURS · 2 332 €"),
         S("Ta femme éclate en", KITC, "medium", [MOM("cry_open", pos="center")], mood="warm", tag="KARIM : 30 JOURS · 2 332 €"),
         S("La petite saute dans", KITC, "wide", [KID("hug", pos="right"), ME("happy", pos="left"), MOM("cry", pos="center")],
           fx=["hearts"], mood="hope", camera="zoom_out", tag="KARIM : 30 JOURS · 2 332 €", focus=0),
         S("tu respires", KITC, "closeup", [ME("smile_closed")], mood="hope", tag="KARIM : 30 JOURS · 2 332 €"),
     ], ["baisse la batte", "Ma fille aussi", "tu respires"]),

    ("Mardi 10h17 · On frappe encore",
     "Dix heures dix-sept. On frappe encore. Trois coups. Secs. Ce n'est pas Karim. Tu ouvres. Deux policiers. "
     "« [H] Monsieur ? Une camionnette volée a été retrouvée cette nuit, devant une boulangerie forcée. Avec vos "
     "empreintes sur le volant. Vous allez devoir nous suivre. » Ta femme te regarde. Et dans ses yeux, tu revois "
     "exactement la même peur que le premier matin. La petite serre son dessin contre elle. Et sur le trottoir d'en "
     "face, adossé à un lampadaire… Momo sourit.",
     [
         S("On frappe encore", ENTRYC, "wide", [], items=[IT("door", "wall")], mood="gloomy", sfx=["knock"], tag="10h17"),
         S("Ce n'est pas Karim", ENTRYC, "medium", [ME("nervous", pos="center")], thought="?", mood="gloomy", tag="10h17"),
         S("Deux policiers", ENTRYC, "wide", [ME("shock", pos="left"), FLIC("stern", pos="right"), C("police", "arms_crossed", pos="right")],
           mood="danger", sfx=["siren"], tag="10h17", focus=1),
         S("Une camionnette volée", STREET, "wide", [CAGOULE("run", pos="left"), TH2("run", pos="right")], items=[IT("bakery_front")], mood="flashback",
           camera="pan_right", tag="10h17"),
         S("Avec vos empreintes", ENTRYC, "closeup", [FLIC("stern")], mood="danger", tag="10h17"),
         S("Vous allez devoir nous", ENTRYC, "medium", [FLIC("point", pos="center")], mood="danger", sfx=["impact"], tag="10h17"),
         S("Ta femme te regarde", ENTRYC, "closeup", [MOM("scared")], mood="danger", tag="10h17"),
         S("la même peur que", ENTRY, "wide", [MOM("cower", pos="right"), KID("cower", pos="right")], mood="flashback"),
         S("La petite serre son", ENTRYC, "medium", [KID("cry", holding="kid_drawing_papa")], mood="danger", tag="10h17"),
         S("Et sur le trottoir", STREET, "wide", [MOMO("arms_crossed", pos="right")], mood="morning", camera="zoom_in", tag="10h17"),
         S("Momo sourit", STREET, "closeup", [MOMO("grin")], mood="danger", sfx=["heartbeat"], tag="10h17"),
     ], ["Deux policiers", "empreintes", "Momo sourit"]),

    ("La suite",
     "Alors… tu dis toute la vérité à la police, quitte à dénoncer Momo et à avoir toute sa bande sur le dos ? Ou "
     "tu te tais pour protéger ta famille… et tu risques la prison ? Dis-moi en commentaire ce que tu ferais. La "
     "partie 5 du monstre arrive très bientôt. Abonne-toi pour ne pas la rater, et regarde les Shorts de la série "
     "sur la chaîne si tu veux revoir chaque moment.",
     [
         S("Alors", ENTRYC, "wide", [ME("think", pos="left"), FLIC("stern", pos="right")], thought="?", mood="gloomy",
           camera="zoom_out", tag="VÉRITÉ OU SILENCE ?"),
         S("quitte à dénoncer Momo", BAR, "medium", [MOMO("angry", pos="center")], mood="danger", tag="VÉRITÉ ?"),
         S("Ou tu te tais", KITC, "wide", [MOM("comfort", pos="right"), KID("hug", pos="right"), ME("sad", pos="left")],
           mood="gloomy", tag="SILENCE ?"),
         S("Dis-moi en commentaire", "black", "wide", [], big="TU FERAIS QUOI ? 👇"),
         S("La partie 5", ENTRYC, "medium", [ME("strong", pos="center")], mood="hope", camera="zoom_in",
           label="LE MONSTRE / PARTIE 5 BIENTÔT"),
         S("Abonne-toi", KITC, "wide", [ME("hug", pos="left"), KID("hug", pos="center"), MOM("smile", pos="right")], fx=["hearts"],
           mood="hope", camera="zoom_out", label="ABONNE-TOI 🔔 / PARTIE 5 BIENTÔT", sfx=["ding"]),
     ], ["commentaire", "partie 5", "Abonne-toi"]),
]

# Short d'annonce (accroche de la longue) — pas publié automatiquement
short_scenes = [
    ("Trois heures du matin. Tu attends dans une camionnette pendant que deux hommes forcent une boulangerie. Mille euros pour attendre.", [
        S("Trois heures du matin", VAN, "medium", [ME("drive")], mood="night", tag=NIGHT),
        S("deux hommes forcent", STREET, "wide", [CAGOULE("push", pos="center", holding="crowbar")], items=[IT("bakery_front")], mood="night", tag=NIGHT),
        S("Mille euros", "black", "wide", [], big="1 000 €"),
    ], ["boulangerie", "Mille euros"]),
    ("Mais cette boulangerie, c'est celle de la seule personne qui t'a aidé. L'histoire complète du monstre est en vidéo longue sur la chaîne.", [
        S("Mais cette boulangerie", BAKERY, "medium", [ROSE("smile", holding="croissant")], mood="flashback"),
        S("L'histoire complète", STREET, "wide", [ME("shock", pos="center")], items=[IT("bakery_front")], mood="night",
          label="LE MONSTRE / VIDÉO LONGUE"),
    ], ["la seule personne", "vidéo longue"]),
]

question = "Et si tu te réveillais dans le corps d'un monstre ?"
script = {
    "question": question,
    "scenes": [{"time_label": t, "narration": n, "shots": sh, "keywords": kw,
                "highlight": t.split(" · ")[-1] in ("Karim", "La batte", "Les phares", "Nour")}
               for t, n, sh, kw in scenes],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in short_scenes],
    "youtube_title": "Tu te réveilles dans le corps d'un monstre (l'histoire complète + la suite)",
    "youtube_description": (
        "Hier, tu es mort. Ce matin, tu te réveilles dans le corps d'un père que sa femme et sa fille appellent le "
        "monstre. Un frigo vide, 4,20 € en poche, 3 000 € de dettes… et un homme avec une batte qui revient dans "
        "7 jours. Toute l'histoire de la série « Le monstre », plus la suite inédite : la nuit où Momo t'a proposé "
        "1 000 €.\n\nTu aurais fait quoi à la fin ? Dis-le en commentaire 👇 La partie 5 arrive bientôt.\n\n"
        "#LeMonstre #Histoire #DeuxièmeChance #Ifstorm"),
    "tags": ["le monstre", "tu te réveilles dans le corps", "réincarnation", "deuxième chance", "histoire", "émotion",
             "famille", "père", "animation", "ifstorm", "et si"],
    "short_title": "Mille euros pour attendre dans une camionnette… 😨 #Shorts",
    "thumbnail_text": "LE MONSTRE",
    "thumbnail_thoughts": ["C'est plus un monstre."],
    "thumbnail_prompt": ("Cartoon illustration, a poor dark apartment doorway, a big bald man in a black jacket raising a "
                         "baseball bat, a tired clean-shaven father standing protectively, a tiny thin 6-year-old girl "
                         "with pigtails stepping in front holding up a child's crayon drawing of a smiling dad, warm "
                         "light vs cold blue shadows, huge expressive faces, saturated colors, no text."),
    "thumbnail_other_label": "KARIM",
    "thumbnail_shot": S("", KITC, "wide", [KID("shield", pos="center"), KARIM("angry", pos="right", holding="baseball_bat"),
                                            ME("shock", pos="left")], mood="danger"),
    "next_episode_teaser": "Vérité ou silence : la police t'emmène",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/longue_monstre")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for _, n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for _, n, _, _ in scenes) + sum(len(n) for n, _, _ in short_scenes)} caractères (longue + Short)")
