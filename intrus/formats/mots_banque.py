"""Mots composés à deviner avec deux ou trois émojis : (réponse, [(émoji, mot dit par l'image)], thème)."""
from __future__ import annotations

_B = """
ANIMALS
BUTTERFLY = butter + fly
DRAGONFLY = dragon_face:DRAGON + fly
FIREFLY = fire + fly
STARFISH = star + fish
GOLDFISH = coin:GOLD + fish
CATFISH = cat_face:CAT + fish
SWORDFISH = crossed_swords:SWORD + fish
CLOWNFISH = clown_face:CLOWN + fish
PARROTFISH = parrot + fish
SEAHORSE = water_wave:SEA + horse_face:HORSE
SEA LION = water_wave:SEA + lion
LADYBUG = woman:LADY + bug
BULLDOG = ox:BULL + dog_face:DOG
BULLFROG = ox:BULL + frog
BOOKWORM = books:BOOK + worm
EARTHWORM = globe_showing_americas:EARTH + worm
BLACKBIRD = black_circle:BLACK + bird
BLUEBIRD = blue_circle:BLUE + bird
RACEHORSE = racing_car:RACE + horse_face:HORSE
NIGHT OWL = crescent_moon:NIGHT + owl
LOVEBIRD = red_heart:LOVE + bird
MOUNTAIN GOAT = mountain + goat
TIGER SHARK = tiger_face:TIGER + shark
HAMMERHEAD SHARK = hammer + shark
ELEPHANT SEAL = elephant + seal
SPIDER MONKEY = spider + monkey_face:MONKEY
BEDBUG = bed + bug
SEASHELL = water_wave:SEA + spiral_shell:SHELL
BIRDHOUSE = bird + house
FOOD
CUPCAKE = teacup_without_handle:CUP + birthday_cake:CAKE
PANCAKE = cooking:PAN + birthday_cake:CAKE
CHEESECAKE = cheese_wedge:CHEESE + birthday_cake:CAKE
CARROT CAKE = carrot + birthday_cake:CAKE
HOT DOG = fire:HOT + dog_face:DOG
POPCORN = collision:POP + ear_of_corn:CORN
MILKSHAKE = glass_of_milk:MILK + handshake:SHAKE
WATERMELON = droplet:WATER + melon
PINEAPPLE = evergreen_tree:PINE + red_apple:APPLE
MEATBALL = cut_of_meat:MEAT + soccer_ball:BALL
EGGPLANT = egg + potted_plant:PLANT
PEANUT = pea_pod:PEA + nut_and_bolt:NUT
PEANUT BUTTER = peanuts:PEANUT + butter
WALNUT = brick:WALL + nut_and_bolt:NUT
GINGERBREAD = ginger_root:GINGER + bread
GARLIC BREAD = garlic + bread
CORNBREAD = ear_of_corn:CORN + bread
CHEESEBURGER = cheese_wedge:CHEESE + hamburger:BURGER
APPLE PIE = red_apple:APPLE + pie
PUMPKIN PIE = jack-o-lantern:PUMPKIN + pie
HOT CHOCOLATE = fire:HOT + chocolate_bar:CHOCOLATE
HOT POTATO = fire:HOT + potato
TEASPOON = teacup_without_handle:TEA + spoon
EGGSHELL = egg + spiral_shell:SHELL
ICE CREAM TRUCK = ice_cream + delivery_truck:TRUCK
LEMON CAKE = lemon + birthday_cake:CAKE
BANANA BREAD = banana + bread
COOKBOOK = cook + open_book:BOOK
AT HOME
KEYHOLE = key + hole
KEYCHAIN = key + chains:CHAIN
DOORBELL = door + bell
BOOKCASE = open_book:BOOK + briefcase:CASE
TOOTHBRUSH = tooth + paintbrush:BRUSH
TOOTHPICK = tooth + pick
ARMCHAIR = flexed_biceps:ARM + chair
WHEELCHAIR = wheel + chair
TEAPOT = teacup_without_handle:TEA + pot_of_food:POT
FLOWERPOT = hibiscus:FLOWER + pot_of_food:POT
TREEHOUSE = deciduous_tree:TREE + house
DOGHOUSE = dog_face:DOG + house
TOOLBOX = hammer_and_wrench:TOOL + package:BOX
MAILBOX = envelope:MAIL + package:BOX
SOAPBOX = soap + package:BOX
BEANBAG = beans:BEAN + handbag:BAG
TEA BAG = teacup_without_handle:TEA + handbag:BAG
PIGGY BANK = pig_face:PIG + bank
STOPWATCH = stop_sign:STOP + watch
SLEEPING BAG = sleeping_face:SLEEPING + handbag:BAG
BIRDBATH = bird + bathtub:BATH
BUBBLE BATH = bubbles:BUBBLE + bathtub:BATH
BATH BOMB = bathtub:BATH + bomb
BEDTIME = bed + alarm_clock:TIME
FISHBOWL = fish + bowl_with_spoon:BOWL
SNOW GLOBE = snowflake:SNOW + globe_showing_americas:GLOBE
FIRE ALARM = fire + alarm_clock:ALARM
HANDBAG = raised_hand:HAND + clutch_bag:BAG
NOTEBOOK = musical_note:NOTE + open_book:BOOK
CHAINSAW = chains:CHAIN + carpentry_saw:SAW
PEOPLE
SNOWMAN = snowflake:SNOW + man
MAILMAN = envelope:MAIL + man
MILKMAN = glass_of_milk:MILK + man
COWBOY = cow_face:COW + boy
ROCKSTAR = rock + star
MOVIE STAR = movie_camera:MOVIE + star
POP STAR = collision:POP + star
EARRING = ear + ring
EARPHONE = ear + mobile_phone:PHONE
EYEBALL = eye + soccer_ball:BALL
TEARDROP = crying_face:TEAR + droplet:DROP
NOSEBLEED = nose + drop_of_blood:BLEED
HEARTBURN = red_heart:HEART + fire:BURN
SWEETHEART = candy:SWEET + red_heart:HEART
SUNBURN = sun + fire:BURN
SUNGLASSES = sun + glasses
BRAINSTORM = brain + cloud_with_lightning:STORM
SLEEPWALKING = sleeping_face:SLEEP + person_walking:WALKING
CATNAP = cat_face:CAT + sleeping_face:NAP
COUCH POTATO = couch_and_lamp:COUCH + potato
BABY SHOWER = baby + shower
HONEYMOON = honey_pot:HONEY + full_moon:MOON
LOVE LETTER = red_heart:LOVE + envelope:LETTER
PARTY ANIMAL = party_popper:PARTY + paw_prints:ANIMAL
HORSESHOE = horse_face:HORSE + running_shoe:SHOE
RAINCOAT = cloud_with_rain:RAIN + coat
OUTSIDE
RAINBOW = cloud_with_rain:RAIN + bow_and_arrow:BOW
SNOWBALL = snowflake:SNOW + soccer_ball:BALL
FOOTBALL = foot + soccer_ball:BALL
FIREBALL = fire + soccer_ball:BALL
SUNFLOWER = sun + hibiscus:FLOWER
MOONLIGHT = crescent_moon:MOON + light_bulb:LIGHT
LIGHTHOUSE = light_bulb:LIGHT + house
GREENHOUSE = green_circle:GREEN + house
WHITE HOUSE = white_circle:WHITE + house
FIRETRUCK = fire + delivery_truck:TRUCK
FIREWOOD = fire + wood
CAMPFIRE = tent:CAMP + fire
SANDCASTLE = beach_with_umbrella:SAND + castle
SCHOOL BUS = school + bus
BUS STOP = bus + stop_sign:STOP
CAR WASH = automobile:CAR + soap:WASH
SPACESHIP = ringed_planet:SPACE + ship
GHOST TOWN = ghost + cityscape:TOWN
WATER WHEEL = droplet:WATER + wheel
MOUNTAIN BIKE = mountain + bicycle:BIKE
RAINDROP = cloud_with_rain:RAIN + droplet:DROP
SNOWSHOE = snowflake:SNOW + running_shoe:SHOE
MOONWALK = full_moon:MOON + person_walking:WALK
FLASHLIGHT = high_voltage:FLASH + light_bulb:LIGHT
TIME BOMB = alarm_clock:TIME + bomb
COWBELL = cow_face:COW + bell
WORLD CUP = globe_showing_americas:WORLD + trophy:CUP
BASKETBALL = basket + soccer_ball:BALL
SEESAW = eyes:SEE + carpentry_saw:SAW
HOT AIR BALLOON = fire:HOT + wind_face:AIR + balloon
TWISTERS
PIRATE = pie + rat
CARPET = automobile:CAR + paw_prints:PET
CROSSBOW = cross_mark:CROSS + bow_and_arrow:BOW
CROSSWALK = cross_mark:CROSS + person_walking:WALK
WATERFALL = droplet:WATER + fallen_leaf:FALL
WATERCOLOR = droplet:WATER + artist_palette:COLOR
SPACE BAR = ringed_planet:SPACE + chocolate_bar:BAR
MONKEY BARS = monkey_face:MONKEY + chocolate_bar:BARS
CATWALK = cat_face:CAT + person_walking:WALK
SNAIL MAIL = snail + envelope:MAIL
PAPER CUT = page_facing_up:PAPER + scissors:CUT
BUTTERCUP = butter + teacup_without_handle:CUP
BLUEBELL = blue_circle:BLUE + bell
RED CARPET = red_circle:RED + automobile:CAR + paw_prints:PET
BLACK HOLE = black_circle:BLACK + hole
SNAKE EYES = snake + eyes
MUSIC BOX = musical_notes:MUSIC + package:BOX
MONEY TREE = money_bag:MONEY + deciduous_tree:TREE
SPIDER PLANT = spider + potted_plant:PLANT
COLD FEET = cold_face:COLD + foot:FEET
BRAIN FREEZE = brain + cold_face:FREEZE
"""


def _lire() -> list[tuple[str, list[tuple[str, str]], str]]:
    out, theme = [], ""
    for l in _B.strip().splitlines():
        if " = " not in l:
            theme = l
            continue
        rep, corps = l.split(" = ")
        parts = []
        for p in corps.split(" + "):
            e, _, mot = p.partition(":")
            parts.append((e, mot or e.replace("_", " ").upper()))
        out.append((rep, parts, theme))
    return out


MOTS = _lire()
