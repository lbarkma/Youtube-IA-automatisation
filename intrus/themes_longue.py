"""Éditions des longues Odd Hunt : une édition par jour, un thème par édition.

Chaque thème donne : la réserve d'emojis des grilles et des mini-jeux, des paires « presque pareilles »
par difficulté (complétées par les mutations d'image du générateur), les objets du bonneteau, du zoom et
du comptage, la miniature (« FIND THE ODD X ») et l'étiquette de l'intro.
Les emojis sont les Fluent Emoji 3D de Microsoft (licence MIT, intrus/emojis/).
"""
from __future__ import annotations

WINTER = {
    "name": "Winter", "icon": "❄️", "color": (0.3, 0.6, 1),
    "pool": ["snowman", "snowflake", "penguin", "polar_bear", "christmas_tree", "hot_beverage", "wrapped_gift", "deer",
             "cold_face", "ice_skate", "sled", "gloves", "scarf", "cookie", "candle", "bell", "mx_claus", "seal", "owl", "ice",
             "snowboarder", "skis", "glowing_star", "teddy_bear", "candy", "fox", "evergreen_tree", "coat", "thermometer"],
    "pairs": {
        "EASY": [("penguin", "seal"), ("polar_bear", "bear"), ("snowflake", "sparkles"), ("hot_beverage", "teacup_without_handle"),
                 ("cookie", "doughnut"), ("fox", "wolf"), ("candy", "lollipop"), ("soccer_ball", "basketball"),
                 ("christmas_tree", "pine_decoration"), ("snowman", "penguin"), ("ice_skate", "sled"), ("cat_face", "dog_face"),
                 ("rabbit_face", "mouse_face"), ("wrapped_gift", "teddy_bear"), ("deer", "fox")],
        "MEDIUM": [("christmas_tree", "evergreen_tree"), ("glowing_star", "star"), ("cloud_with_snow", "cloud_with_rain"),
                   ("star-struck", "smiling_face_with_heart-eyes"), ("mouse_face", "hamster"), ("volleyball", "baseball"),
                   ("hatching_chick", "baby_chick"), ("face_with_tears_of_joy", "rolling_on_the_floor_laughing"),
                   ("grinning_squinting_face", "face_with_tears_of_joy"), ("cupcake", "shortcake"), ("bird", "dove")],
        "HARD": [("snowman", "snowman_without_snow"), ("bell", "bell_with_slash"), ("grinning_face", "grinning_face_with_big_eyes"),
                 ("grinning_face_with_smiling_eyes", "beaming_face_with_smiling_eyes"), ("baby_chick", "front-facing_baby_chick"),
                 ("snow-capped_mountain", "mountain"), ("tanabata_tree", "pine_decoration")],
    },
    "prizes": ["snowflake", "glowing_star", "wrapped_gift", "candy", "cookie", "penguin"],
    "zoom": ["penguin", "polar_bear", "snowman", "deer", "owl", "fox", "seal", "bear", "wolf", "mx_claus", "hot_beverage",
             "ice_skate", "teddy_bear", "sled"],
    "count": [("snowman", "snowman_without_snow"), ("penguin", "seal"), ("christmas_tree", "evergreen_tree"),
              ("glowing_star", "star"), ("snowflake", "sparkles")],
    "thumb": ("SNOWMAN", "snowman", "penguin"),
    "thumbs": [("SNOWMAN", "snowman", "penguin"), ("PENGUIN", "penguin", "seal"), ("FOX", "fox", "wolf"),
               ("SNOWFLAKE", "snowflake", "sparkles"), ("OWL", "owl", "bird")],
    "intro": ["glowing_star", "hot_beverage", "snowflake", "wrapped_gift"],
}

CHRISTMAS = {
    "name": "Christmas", "icon": "🎄", "color": (0.85, 0.15, 0.2),
    "pool": ["christmas_tree", "wrapped_gift", "mx_claus", "bell", "candle", "deer", "snowman", "glowing_star", "cookie",
             "candy", "lollipop", "teddy_bear", "ribbon", "socks", "sparkles", "pine_decoration", "hot_beverage", "glass_of_milk",
             "gloves", "scarf", "sled", "fireworks", "sparkler", "party_popper", "confetti_ball", "shortcake", "snowflake"],
    "pairs": {
        "EASY": [("wrapped_gift", "ribbon"), ("christmas_tree", "snowman"), ("bell", "candle"), ("cookie", "doughnut"),
                 ("candy", "lollipop"), ("socks", "gloves"), ("deer", "fox"), ("mx_claus", "snowman"), ("teddy_bear", "bear"),
                 ("hot_beverage", "glass_of_milk"), ("fireworks", "sparkler")],
        "MEDIUM": [("christmas_tree", "evergreen_tree"), ("glowing_star", "star"), ("party_popper", "confetti_ball"),
                   ("christmas_tree", "pine_decoration"), ("fireworks", "sparkles"), ("hot_beverage", "teacup_without_handle"),
                   ("cupcake", "shortcake")],
        "HARD": [("snowman", "snowman_without_snow"), ("bell", "bell_with_slash"), ("tanabata_tree", "pine_decoration"),
                 ("glowing_star", "star")],
    },
    "prizes": ["wrapped_gift", "glowing_star", "candy", "cookie", "bell", "ribbon"],
    "zoom": ["mx_claus", "christmas_tree", "wrapped_gift", "deer", "snowman", "teddy_bear", "bell", "candle", "socks",
             "cookie", "hot_beverage", "sled", "ribbon"],
    "count": [("wrapped_gift", "ribbon"), ("christmas_tree", "evergreen_tree"), ("glowing_star", "star"),
              ("candy", "lollipop"), ("bell", "candle")],
    "thumb": ("GIFT", "wrapped_gift", "ribbon"),
    "thumbs": [("GIFT", "wrapped_gift", "ribbon"), ("SANTA", "mx_claus", "snowman"), ("TREE", "christmas_tree", "evergreen_tree"),
               ("BELL", "bell", "candle"), ("SOCK", "socks", "gloves"), ("DEER", "deer", "fox"), ("STAR", "glowing_star", "star"),
               ("COOKIE", "cookie", "doughnut")],
    "intro": ["christmas_tree", "wrapped_gift", "mx_claus", "bell"],
}

ANIMALS = {
    "name": "Animals", "icon": "🐼", "color": (0.2, 0.7, 0.35),
    "pool": ["dog_face", "cat_face", "rabbit_face", "mouse_face", "hamster", "bear", "fox", "wolf", "panda", "koala",
             "tiger_face", "lion", "cow_face", "pig_face", "monkey_face", "frog", "owl", "penguin", "chicken", "unicorn",
             "elephant", "giraffe", "zebra", "hedgehog", "sloth", "parrot", "flamingo", "turtle", "snail", "butterfly"],
    "pairs": {
        "EASY": [("dog_face", "cat_face"), ("panda", "koala"), ("lion", "tiger_face"), ("cow_face", "pig_face"),
                 ("frog", "turtle"), ("giraffe", "zebra"), ("owl", "parrot"), ("monkey_face", "bear"), ("unicorn", "horse_face"),
                 ("penguin", "chicken"), ("elephant", "hedgehog")],
        "MEDIUM": [("rabbit_face", "mouse_face"), ("mouse_face", "hamster"), ("fox", "wolf"), ("bear", "koala"),
                   ("hatching_chick", "baby_chick"), ("bird", "dove"), ("polar_bear", "bear"), ("tiger_face", "cat_face")],
        "HARD": [("baby_chick", "front-facing_baby_chick"), ("panda", "koala"), ("hamster", "mouse_face")],
    },
    "prizes": ["panda", "rabbit_face", "frog", "hamster", "unicorn", "owl"],
    "zoom": ["panda", "koala", "lion", "tiger_face", "elephant", "giraffe", "zebra", "monkey_face", "frog", "owl",
             "unicorn", "hedgehog", "sloth", "flamingo"],
    "count": [("dog_face", "cat_face"), ("rabbit_face", "mouse_face"), ("fox", "wolf"), ("panda", "koala"),
              ("lion", "tiger_face")],
    "thumb": ("PANDA", "panda", "koala"),
    "intro": ["panda", "lion", "unicorn", "frog"],
}

SWEETS = {
    "name": "Sweets", "icon": "🍩", "color": (0.95, 0.4, 0.7),
    "pool": ["cupcake", "shortcake", "doughnut", "cookie", "candy", "lollipop", "chocolate_bar", "ice_cream", "soft_ice_cream",
             "shaved_ice", "pie", "birthday_cake", "custard", "honey_pot", "popcorn", "bubble_tea", "cup_with_straw",
             "glass_of_milk", "hot_beverage", "strawberry", "cherries", "pizza", "hamburger", "french_fries", "hot_dog", "taco"],
    "pairs": {
        "EASY": [("cupcake", "doughnut"), ("candy", "lollipop"), ("pizza", "hamburger"), ("french_fries", "popcorn"),
                 ("hot_dog", "taco"), ("cookie", "pie"), ("chocolate_bar", "candy"), ("honey_pot", "glass_of_milk"),
                 ("strawberry", "cherries"), ("bubble_tea", "hot_beverage")],
        "MEDIUM": [("ice_cream", "soft_ice_cream"), ("ice_cream", "shaved_ice"), ("cupcake", "shortcake"),
                   ("shortcake", "birthday_cake"), ("bubble_tea", "cup_with_straw"), ("custard", "pie"),
                   ("hot_beverage", "teacup_without_handle")],
        "HARD": [("ice_cream", "soft_ice_cream"), ("shortcake", "birthday_cake"), ("cookie", "doughnut")],
    },
    "prizes": ["doughnut", "cupcake", "candy", "lollipop", "cookie", "ice_cream"],
    "zoom": ["cupcake", "doughnut", "birthday_cake", "ice_cream", "lollipop", "pizza", "hamburger", "hot_dog", "taco",
             "popcorn", "honey_pot", "chocolate_bar", "pie"],
    "count": [("doughnut", "cookie"), ("ice_cream", "soft_ice_cream"), ("cupcake", "shortcake"), ("candy", "lollipop"),
              ("pizza", "pie")],
    "thumb": ("DONUT", "doughnut", "cookie"),
    "intro": ["doughnut", "cupcake", "ice_cream", "lollipop"],
}

OCEAN = {
    "name": "Ocean", "icon": "🐠", "color": (0.1, 0.55, 0.85),
    "pool": ["fish", "tropical_fish", "blowfish", "shark", "octopus", "crab", "lobster", "shrimp", "squid", "dolphin",
             "whale", "spouting_whale", "seal", "spiral_shell", "coral", "water_wave", "jellyfish", "otter", "turtle",
             "penguin", "flamingo", "coconut"],
    "pairs": {
        "EASY": [("octopus", "squid"), ("crab", "lobster"), ("shark", "dolphin"), ("turtle", "frog"), ("seal", "otter"),
                 ("jellyfish", "octopus"), ("spiral_shell", "snail"), ("coral", "water_wave"), ("penguin", "seal")],
        "MEDIUM": [("fish", "tropical_fish"), ("whale", "spouting_whale"), ("lobster", "shrimp"), ("dolphin", "whale"),
                   ("blowfish", "tropical_fish"), ("seal", "otter")],
        "HARD": [("whale", "spouting_whale"), ("fish", "tropical_fish"), ("octopus", "squid")],
    },
    "prizes": ["tropical_fish", "crab", "octopus", "spiral_shell", "turtle", "dolphin"],
    "zoom": ["fish", "tropical_fish", "blowfish", "shark", "octopus", "crab", "lobster", "dolphin", "whale", "jellyfish",
             "otter", "turtle", "seal"],
    "count": [("fish", "tropical_fish"), ("crab", "lobster"), ("octopus", "squid"), ("dolphin", "shark"),
              ("whale", "spouting_whale")],
    "thumb": ("FISH", "tropical_fish", "blowfish"),
    "intro": ["tropical_fish", "octopus", "crab", "dolphin"],
}

FRUIT = {
    "name": "Fruit", "icon": "🍓", "color": (0.95, 0.35, 0.25),
    "pool": ["red_apple", "green_apple", "pear", "tangerine", "lemon", "banana", "watermelon", "grapes", "strawberry",
             "cherries", "peach", "pineapple", "mango", "kiwi_fruit", "coconut", "blueberries", "melon", "avocado", "carrot",
             "ear_of_corn", "potato"],
    "hors_titre": {"carrot", "ear_of_corn", "potato"},  # légumes : dans les grilles, jamais dans le titre (« Potato » le 23/12)
    "pairs": {
        "EASY": [("banana", "lemon"), ("watermelon", "melon"), ("grapes", "blueberries"), ("pineapple", "coconut"),
                 ("strawberry", "cherries"), ("carrot", "ear_of_corn"), ("avocado", "kiwi_fruit"), ("potato", "coconut")],
        "MEDIUM": [("red_apple", "green_apple"), ("green_apple", "pear"), ("tangerine", "peach"), ("peach", "mango"),
                   ("lemon", "tangerine"), ("melon", "kiwi_fruit")],
        "HARD": [("red_apple", "green_apple"), ("peach", "mango"), ("tangerine", "peach")],
    },
    "prizes": ["strawberry", "cherries", "banana", "red_apple", "pineapple", "watermelon"],
    "zoom": ["red_apple", "pear", "tangerine", "lemon", "banana", "watermelon", "grapes", "strawberry", "pineapple",
             "kiwi_fruit", "coconut", "avocado", "cherries"],
    "count": [("red_apple", "green_apple"), ("strawberry", "cherries"), ("lemon", "tangerine"), ("grapes", "blueberries"),
              ("peach", "mango")],
    "thumb": ("APPLE", "red_apple", "green_apple"),
    "intro": ["strawberry", "banana", "watermelon", "pineapple"],
}

VEGETABLES = {  # 24/12 : « Vegetables » marche chez 3 chaînes de quiz en décembre (346 k, 36 k, 24 k vues)
    "name": "Vegetables", "icon": "🥕", "color": (0.3, 0.7, 0.25),
    "pool": ["eggplant", "hot_pepper", "cucumber", "tomato", "garlic", "onion", "bell_pepper", "leafy_green", "beans",
             "ginger_root", "pea_pod", "olive", "chestnut", "roasted_sweet_potato", "peanuts", "broccoli", "carrot",
             "mushroom", "green_salad", "potato", "ear_of_corn"],
    "pairs": {
        "EASY": [("eggplant", "hot_pepper"), ("tomato", "onion"), ("broccoli", "mushroom"), ("cucumber", "carrot"),
                 ("garlic", "chestnut"), ("pea_pod", "ear_of_corn"), ("bell_pepper", "tomato"), ("leafy_green", "green_salad")],
        "MEDIUM": [("onion", "garlic"), ("potato", "peanuts"), ("leafy_green", "broccoli"), ("cucumber", "pea_pod"),
                   ("carrot", "roasted_sweet_potato"), ("olive", "bell_pepper"), ("ginger_root", "peanuts")],
        "HARD": [("onion", "garlic"), ("cucumber", "pea_pod"), ("leafy_green", "broccoli")],
    },
    "prizes": ["tomato", "carrot", "eggplant", "broccoli", "hot_pepper", "mushroom"],
    "zoom": ["eggplant", "hot_pepper", "cucumber", "tomato", "garlic", "onion", "broccoli", "ginger_root", "pea_pod",
             "beans", "mushroom", "olive", "peanuts"],
    "count": [("tomato", "hot_pepper"), ("onion", "garlic"), ("cucumber", "pea_pod"), ("broccoli", "leafy_green"),
              ("carrot", "roasted_sweet_potato")],
    "thumb": ("CARROT", "carrot", "broccoli"),  # pas la tomate : trop proche des pommes rouges de Fruit
    "intro": ["carrot", "tomato", "broccoli", "eggplant"],
}

SPORTS = {
    "name": "Sports", "icon": "⚽", "color": (0.15, 0.6, 0.3),
    "pool": ["soccer_ball", "basketball", "volleyball", "baseball", "softball", "american_football", "rugby_football",
             "tennis", "bowling", "ping_pong", "badminton", "ice_hockey", "field_hockey", "flying_disc", "boxing_glove",
             "trophy", "1st_place_medal", "sports_medal", "goal_net", "flag_in_hole", "skis", "ice_skate", "sled"],
    "pairs": {
        "EASY": [("soccer_ball", "basketball"), ("trophy", "1st_place_medal"), ("tennis", "ping_pong"),
                 ("bowling", "boxing_glove"), ("goal_net", "flag_in_hole"), ("skis", "sled"), ("flying_disc", "volleyball")],
        "MEDIUM": [("american_football", "rugby_football"), ("baseball", "softball"), ("volleyball", "soccer_ball"),
                   ("1st_place_medal", "sports_medal"), ("ice_hockey", "field_hockey"), ("badminton", "tennis")],
        "HARD": [("american_football", "rugby_football"), ("baseball", "softball"), ("1st_place_medal", "sports_medal")],
    },
    "prizes": ["soccer_ball", "trophy", "basketball", "1st_place_medal", "tennis", "bowling"],
    "zoom": ["soccer_ball", "basketball", "volleyball", "american_football", "tennis", "bowling", "ping_pong", "badminton",
             "boxing_glove", "trophy", "goal_net", "ice_hockey", "flying_disc"],
    "count": [("soccer_ball", "volleyball"), ("baseball", "softball"), ("american_football", "rugby_football"),
              ("trophy", "sports_medal"), ("tennis", "ping_pong")],
    "thumb": ("BALL", "soccer_ball", "volleyball"),
    "intro": ["soccer_ball", "trophy", "basketball", "tennis"],
}

SPACE = {
    "name": "Space", "icon": "🚀", "color": (0.45, 0.25, 0.85),
    "pool": ["rocket", "ringed_planet", "alien", "robot", "flying_saucer", "comet", "crescent_moon", "full_moon",
             "star", "glowing_star", "milky_way", "satellite", "telescope", "globe_showing_americas", "shooting_star",
             "sun_with_face", "sparkles", "gem_stone", "crown"],
    "pairs": {
        "EASY": [("rocket", "flying_saucer"), ("alien", "robot"), ("sun", "full_moon"), ("telescope", "satellite"),
                 ("ringed_planet", "globe_showing_americas"), ("comet", "rocket"), ("gem_stone", "crown")],
        "MEDIUM": [("star", "glowing_star"), ("glowing_star", "shooting_star"), ("sun", "sun_with_face"),
                   ("full_moon", "crescent_moon"), ("comet", "shooting_star"), ("sparkles", "glowing_star")],
        "HARD": [("star", "glowing_star"), ("sun", "sun_with_face")],
    },
    "prizes": ["glowing_star", "alien", "rocket", "gem_stone", "ringed_planet", "crown"],
    "zoom": ["rocket", "ringed_planet", "alien", "robot", "flying_saucer", "comet", "full_moon", "sun", "satellite",
             "telescope", "globe_showing_americas", "milky_way"],
    "count": [("star", "glowing_star"), ("alien", "robot"), ("rocket", "flying_saucer"), ("full_moon", "crescent_moon"),
              ("sun", "sun_with_face")],
    "thumb": ("ALIEN", "alien", "robot"),
    "intro": ["rocket", "alien", "ringed_planet", "flying_saucer"],
}

FARM = {
    "name": "Farm", "icon": "🐄", "color": (0.85, 0.6, 0.15),
    "pool": ["cow_face", "pig_face", "chicken", "rooster", "ewe", "goat", "horse_face", "duck", "tractor", "ear_of_corn",
             "carrot", "egg", "baby_chick", "hatching_chick", "rabbit", "sunflower", "honeybee", "potato", "dog_face",
             "cat_face", "red_apple", "honey_pot", "glass_of_milk"],
    "pairs": {
        "EASY": [("cow_face", "pig_face"), ("tractor", "sunflower"), ("carrot", "ear_of_corn"), ("duck", "chicken"),
                 ("honeybee", "butterfly"), ("dog_face", "cat_face"), ("egg", "potato"), ("horse_face", "unicorn")],
        "MEDIUM": [("chicken", "rooster"), ("ewe", "goat"), ("rabbit", "rabbit_face"), ("hatching_chick", "baby_chick"),
                   ("honey_pot", "glass_of_milk"), ("duck", "dove")],
        "HARD": [("baby_chick", "front-facing_baby_chick"), ("chicken", "rooster"), ("ewe", "goat")],
    },
    "prizes": ["egg", "baby_chick", "carrot", "sunflower", "honey_pot", "red_apple"],
    "zoom": ["cow_face", "pig_face", "chicken", "rooster", "ewe", "goat", "horse_face", "duck", "tractor", "sunflower",
             "honeybee", "rabbit", "carrot"],
    "count": [("chicken", "rooster"), ("ewe", "goat"), ("cow_face", "pig_face"), ("carrot", "ear_of_corn"),
              ("baby_chick", "hatching_chick")],
    "thumb": ("CHICK", "baby_chick", "hatching_chick"),
    "intro": ["cow_face", "pig_face", "tractor", "chicken"],
}

FACES = {
    "name": "Emoji Faces", "icon": "😀", "color": (0.95, 0.7, 0.1),
    "pool": ["grinning_face", "grinning_face_with_big_eyes", "grinning_face_with_smiling_eyes", "beaming_face_with_smiling_eyes",
             "grinning_squinting_face", "face_with_tears_of_joy", "rolling_on_the_floor_laughing", "star-struck",
             "smiling_face_with_heart-eyes", "smiling_face_with_sunglasses", "nerd_face", "cold_face", "ghost", "alien",
             "robot", "sun_with_face", "cat_face", "dog_face", "monkey_face", "frog"],
    "pairs": {
        "EASY": [("smiling_face_with_sunglasses", "nerd_face"), ("ghost", "alien"), ("cold_face", "grinning_face"),
                 ("robot", "alien"), ("cat_face", "dog_face"), ("sun_with_face", "grinning_face")],
        "MEDIUM": [("star-struck", "smiling_face_with_heart-eyes"), ("face_with_tears_of_joy", "rolling_on_the_floor_laughing"),
                   ("grinning_squinting_face", "face_with_tears_of_joy"), ("grinning_face", "grinning_squinting_face")],
        "HARD": [("grinning_face", "grinning_face_with_big_eyes"), ("grinning_face_with_smiling_eyes", "beaming_face_with_smiling_eyes"),
                 ("grinning_face_with_big_eyes", "grinning_face_with_smiling_eyes")],
    },
    "prizes": ["star-struck", "ghost", "alien", "smiling_face_with_sunglasses", "nerd_face", "robot"],
    "zoom": ["star-struck", "smiling_face_with_heart-eyes", "smiling_face_with_sunglasses", "nerd_face", "cold_face", "ghost",
             "alien", "robot", "face_with_tears_of_joy", "monkey_face", "frog"],
    "count": [("grinning_face", "grinning_face_with_big_eyes"), ("star-struck", "smiling_face_with_heart-eyes"),
              ("ghost", "alien"), ("face_with_tears_of_joy", "rolling_on_the_floor_laughing")],
    "thumb": ("SMILEY", "grinning_face", "grinning_face_with_big_eyes"),
    "intro": ["star-struck", "smiling_face_with_sunglasses", "ghost", "nerd_face"],
}

# 22/12 (Bryan : « fais attention aux doublons sur Odd Hunt ») : dernière Noël sur une réserve presque toute neuve
# (jouets, fête, repas de Noël) au lieu des 27 objets déjà passés dans les 5 éditions précédentes.
CHRISTMAS2 = {
    "name": "Christmas", "icon": "🎄", "color": (0.05, 0.5, 0.28),
    "pool": ["mrs_claus", "baby_angel", "church", "turkey", "bottle_with_popping_cork", "house_with_garden",
             "drum", "trumpet", "violin", "locomotive", "nesting_dolls", "package", "love_letter", "yo-yo", "kite", "video_game",
             "postbox", "top_hat", "puzzle_piece", "light_bulb", "musical_notes", "wood", "poultry_leg", "guitar", "robot", "teddy_bear",
             "christmas_tree", "mx_claus"],
    "pairs": {
        "EASY": [("mrs_claus", "mx_claus"), ("drum", "trumpet"), ("church", "house"), ("turkey", "poultry_leg"),
                 ("package", "love_letter"), ("yo-yo", "puzzle_piece"), ("violin", "guitar"), ("locomotive", "robot"),
                 ("baby_angel", "mrs_claus"), ("video_game", "joystick"), ("kite", "bottle_with_popping_cork")],
        "MEDIUM": [("house_with_garden", "house"), ("love_letter", "envelope"), ("musical_notes", "musical_note"),
                   ("trumpet", "saxophone"), ("violin", "guitar"), ("poultry_leg", "meat_on_bone")],
        "HARD": [("house_with_garden", "house"), ("love_letter", "envelope"), ("musical_notes", "musical_note")],
    },
    "prizes": ["yo-yo", "nesting_dolls", "package", "love_letter", "drum", "light_bulb"],
    "zoom": ["mrs_claus", "turkey", "drum", "trumpet", "violin", "locomotive", "nesting_dolls", "yo-yo", "kite", "video_game",
             "church", "postbox"],
    "count": [("drum", "yo-yo"), ("package", "love_letter"), ("violin", "trumpet"), ("mrs_claus", "baby_angel")],
    "thumb": ("MRS CLAUS", "mrs_claus", "mx_claus"),
    "intro": ["mrs_claus", "nesting_dolls", "drum", "package"],
}

VEHICLES = {
    "name": "Vehicles", "icon": "🚗", "color": (0.95, 0.45, 0.1),
    "pool": ["automobile", "taxi", "police_car", "ambulance", "fire_engine", "delivery_truck", "articulated_lorry", "bus",
             "trolleybus", "minibus", "racing_car", "sport_utility_vehicle", "pickup_truck", "motorcycle", "motor_scooter",
             "bicycle", "kick_scooter", "locomotive", "high-speed_train", "tram", "helicopter", "airplane", "small_airplane",
             "sailboat", "speedboat", "ship", "ferry", "canoe", "skateboard", "tractor"],
    "pairs": {
        "EASY": [("helicopter", "airplane"), ("bicycle", "kick_scooter"), ("sailboat", "speedboat"), ("tractor", "locomotive"),
                 ("fire_engine", "ambulance"), ("motorcycle", "bicycle"), ("tram", "bus"), ("canoe", "sailboat")],
        "MEDIUM": [("airplane", "small_airplane"), ("motorcycle", "motor_scooter"), ("bullet_train", "high-speed_train"),
                   ("bus", "trolleybus"), ("ship", "ferry"), ("delivery_truck", "articulated_lorry"), ("taxi", "police_car"),
                   ("automobile", "pickup_truck")],
        "HARD": [("bus", "minibus"), ("oncoming_automobile", "oncoming_taxi"), ("trolleybus", "minibus"),
                 ("automobile", "sport_utility_vehicle"), ("oncoming_police_car", "oncoming_taxi")],
    },
    "prizes": ["automobile", "taxi", "racing_car", "airplane", "skateboard", "helicopter"],
    "zoom": ["taxi", "police_car", "fire_engine", "ambulance", "racing_car", "helicopter", "tractor", "sailboat", "bicycle",
             "locomotive", "tram", "motorcycle"],
    "count": [("taxi", "police_car"), ("helicopter", "airplane"), ("bicycle", "motorcycle"), ("sailboat", "speedboat")],
    "thumb": ("CAR", "automobile", "taxi"),
    "intro": ["racing_car", "airplane", "taxi", "locomotive"],
}

OBJECTS = {
    "name": "Everyday Objects", "icon": "💡", "color": (0.45, 0.35, 0.9),
    "pool": ["light_bulb", "key", "locked", "scissors", "hammer", "backpack", "handbag", "briefcase", "umbrella",
             "glasses", "alarm_clock", "watch", "mobile_phone", "laptop", "camera", "television", "books", "pencil", "paperclip",
             "broom", "toothbrush", "soap", "bathtub", "chair", "door", "magnet", "battery", "flashlight", "basket", "bucket"],
    "pairs": {
        "EASY": [("key", "scissors"), ("hammer", "wrench"), ("chair", "door"), ("bucket", "basket"), ("alarm_clock", "watch"),
                 ("backpack", "umbrella"), ("light_bulb", "flashlight"), ("laptop", "television"), ("pencil", "toothbrush")],
        "MEDIUM": [("key", "old_key"), ("glasses", "sunglasses"), ("handbag", "briefcase"), ("mobile_phone", "battery"),
                   ("broom", "toothbrush")],
        "HARD": [("locked", "unlocked"), ("camera", "camera_with_flash"), ("key", "old_key"), ("glasses", "sunglasses")],
    },
    "prizes": ["key", "watch", "light_bulb", "magnet", "soap", "camera"],
    "zoom": ["alarm_clock", "scissors", "camera", "backpack", "television", "books", "umbrella", "hammer", "magnet", "watch",
             "flashlight", "bathtub"],
    "count": [("key", "scissors"), ("alarm_clock", "watch"), ("hammer", "wrench"), ("backpack", "handbag")],
    "thumb": ("KEY", "key", "scissors"),
    "intro": ["light_bulb", "alarm_clock", "key", "camera"],
}

GARDEN = {
    "name": "Garden", "icon": "🌻", "color": (0.9, 0.3, 0.6),
    "pool": ["sunflower", "rose", "tulip", "hibiscus", "blossom", "cherry_blossom", "bouquet", "wilted_flower",
             "four_leaf_clover", "herb", "maple_leaf", "fallen_leaf", "seedling", "potted_plant", "deciduous_tree", "palm_tree",
             "cactus", "mushroom", "butterfly", "honeybee", "lady_beetle", "ant", "snail", "bug", "cricket", "spider", "worm",
             "beetle"],
    "pairs": {
        "EASY": [("sunflower", "rose"), ("butterfly", "honeybee"), ("cactus", "palm_tree"), ("mushroom", "snail"),
                 ("lady_beetle", "spider"), ("tulip", "blossom"), ("bug", "worm"), ("maple_leaf", "herb")],
        "MEDIUM": [("rose", "tulip"), ("cherry_blossom", "hibiscus"), ("lady_beetle", "beetle"), ("sunflower", "blossom"),
                   ("seedling", "potted_plant"), ("ant", "spider"), ("rose", "wilted_flower"), ("maple_leaf", "fallen_leaf")],
        "HARD": [("four_leaf_clover", "shamrock"), ("rose", "tulip"), ("deciduous_tree", "evergreen_tree")],
    },
    "prizes": ["lady_beetle", "rose", "mushroom", "butterfly", "cherry_blossom", "snail"],
    "zoom": ["sunflower", "rose", "hibiscus", "cactus", "mushroom", "butterfly", "honeybee", "lady_beetle", "snail", "beetle",
             "palm_tree", "bouquet"],
    "count": [("rose", "sunflower"), ("butterfly", "honeybee"), ("lady_beetle", "snail"), ("mushroom", "cactus")],
    "thumb": ("LADYBUG", "lady_beetle", "beetle"),
    "intro": ["sunflower", "lady_beetle", "mushroom", "butterfly"],
}

FOOD = {
    "name": "Food", "icon": "🍔", "color": (0.85, 0.2, 0.15),
    "pool": ["hamburger", "burrito", "sandwich", "stuffed_flatbread", "bacon", "cheese_wedge", "meat_on_bone", "poultry_leg",
             "cut_of_meat", "cooking", "pancakes", "waffle", "croissant", "baguette_bread", "bread", "bagel", "pretzel",
             "spaghetti", "sushi", "bento_box", "rice_ball", "cooked_rice", "steaming_bowl", "curry_rice", "dumpling",
             "green_salad", "falafel", "broccoli", "fried_shrimp", "pot_of_food"],
    "pairs": {
        "EASY": [("hamburger", "sandwich"), ("croissant", "pretzel"), ("cheese_wedge", "bread"), ("sushi", "rice_ball"),
                 ("broccoli", "bacon"), ("pancakes", "bagel"), ("spaghetti", "steaming_bowl"), ("cooking", "pot_of_food")],
        "MEDIUM": [("pancakes", "waffle"), ("meat_on_bone", "poultry_leg"), ("bread", "baguette_bread"),
                   ("burrito", "stuffed_flatbread"), ("green_salad", "curry_rice"), ("cooked_rice", "steaming_bowl"),
                   ("croissant", "dumpling")],
        "HARD": [("cooked_rice", "curry_rice"), ("green_salad", "cooked_rice"), ("meat_on_bone", "poultry_leg")],
    },
    "prizes": ["hamburger", "croissant", "sushi", "cheese_wedge", "pretzel", "bagel"],
    "zoom": ["hamburger", "sandwich", "sushi", "croissant", "pretzel", "broccoli", "bacon", "cheese_wedge", "spaghetti",
             "waffle", "cooking", "bento_box"],
    "count": [("hamburger", "sandwich"), ("croissant", "pretzel"), ("sushi", "rice_ball"), ("broccoli", "cheese_wedge")],
    "thumb": ("BURGER", "hamburger", "sandwich"),
    "intro": ["hamburger", "sushi", "croissant", "pancakes"],
}

from intrus import formats  # noqa: E402
from intrus.chiffres import THEME as CHIFFRES  # noqa: E402

# Ordre des éditions (graine 1 = Winter 13/12, 2 = Christmas 14/12, 3 = Animals 15/12).
# 15/12 point stats : Christmas fait 3x les vues de Winter au même âge → éditions de Noël un jour sur deux
# jusqu'au 25/12 (graines 4 à 13 = 16 au 25/12), puis la rotation normale.
ORDER = [WINTER, CHRISTMAS, ANIMALS, SWEETS, OCEAN, FRUIT, SPORTS, SPACE, FARM, FACES]
SCHEDULE = [WINTER, CHRISTMAS, ANIMALS,
            CHRISTMAS, SWEETS, CHRISTMAS, WINTER, CHRISTMAS,
            # 20/12 : Winter = le plus faible deux fois (178 vues/24 h vs 515 Noël) → plus de Winter ; Noël jusqu'au 25/12
            CHRISTMAS,
            # 22/12 : chaque reprise d'un thème démarre plus bas (Noël 1,8 k → 569 → 876 → 228 → 7 vues, Winter 796 → 357)
            # et 27 grilles sur 32 du 21/12 étaient déjà dans celle du 16/12 → d'abord les thèmes jamais sortis,
            # une seule longue de Noël, le 24/12, et jamais deux fois le même thème à moins de ~8 jours.
            # 23/12 : plus jamais le même jeu deux jours de suite → chiffres et lettres un jour sur deux.
            OCEAN, FRUIT, CHIFFRES, CHRISTMAS2]
# Après le 25/12 : ni Noël ni Winter. 12 thèmes qui tournent : un thème ne revient que 12 jours plus tard, avec des
# grilles jamais montrées (longue.build) et le contrôle anti-doublon (intrus/doublons.py) avant chaque publication.
# 27/12 : « trouve l'intrus » n'est plus qu'une longue sur quatre (intrus/formats) ; parmi elles, une sur quatre est en chiffres
# et lettres et les autres suivent AFTER dans l'ordre.
AFTER = [VEGETABLES, SPACE, FARM, SPORTS, VEHICLES, FACES, GARDEN, OBJECTS, FOOD, ANIMALS, SWEETS, OCEAN, FRUIT]


def _theme(seed: int) -> dict:
    if seed <= len(SCHEDULE):
        return SCHEDULE[seed - 1]
    if seed < formats.PREMIERE:  # graine 14, déjà publiée
        return CHIFFRES
    n = formats.rang_intrus(seed)
    return CHIFFRES if n % 4 == 3 else AFTER[(n - n // 4) % len(AFTER)]


def _edition(seed: int) -> tuple[dict, int]:
    th = _theme(seed)
    return th, 1 + sum(1 for s in range(1, seed) if formats.nom_de(s) == formats.INTRUS and _theme(s) is th)


def for_seed(seed: int) -> dict:
    return _edition(seed)[0]


def round_of(seed: int) -> int:
    return _edition(seed)[1]
