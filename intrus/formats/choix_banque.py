"""« Tu préfères… mais » : émoji | choix A | piège A || émoji | choix B | piège B. Tout est inventé pour la chaîne."""
from __future__ import annotations

_B = """
SUPERPOWERS
dove | FLY LIKE A BIRD | only 1 meter above the ground || ghost | TURN INVISIBLE | only when nobody is looking
brain | READ MINDS | everyone can read yours too || hourglass_done | STOP TIME | you can't move either
flexed_biceps | BE SUPER STRONG | you break every phone you touch || running_shoe | BE SUPER FAST | you can only turn left
speaking_head | SPEAK EVERY LANGUAGE | but only by shouting || paw_prints | TALK TO ANIMALS | they are all very rude
fish | BREATHE UNDERWATER | you always smell like fish || fire | NEVER FEEL COLD | you glow in the dark
collision | TELEPORT ANYWHERE | your clothes stay behind || alarm_clock | GO BACK 1 MINUTE | you get hiccups every time
eyes | SEE THROUGH WALLS | you can't switch it off || ear | HEAR EVERYTHING | even people chewing next door
magic_wand | MOVE THINGS WITH YOUR MIND | only bananas || cloud_with_lightning | CONTROL THE WEATHER | it always rains on you
elephant | GROW AS BIG AS A HOUSE | you stay hungry like one || ant | SHRINK TO ANT SIZE | cats start to notice you
crystal_ball | SEE THE FUTURE | only the boring parts || robot | NEVER GET TIRED | you beep when you walk
red_heart | HEAL ANY WOUND | you must sing while doing it || shield | BE UNBREAKABLE | you weigh 500 kilos
snowflake | FREEZE ANYTHING | your drinks too || fire | SHOOT FIRE FROM YOUR HANDS | no more ice cream for you
frog | JUMP OVER BUILDINGS | landing is your problem || spider | WALK ON WALLS | you leave sticky footprints
brain | REMEMBER EVERYTHING | also every embarrassing moment || light_bulb | LEARN ANYTHING IN 1 HOUR | you forget it at midnight
ninja | HAVE 5 CLONES OF YOU | they never agree with you || lizard | CHANGE YOUR FACE | it lasts a full month
sleeping_face | NEVER NEED SLEEP | you yawn all day anyway || cooking | NEVER NEED FOOD | you still smell every pizza
dog_face | HAVE A TALKING DOG | he tells your secrets || dragon_face | HAVE A TINY DRAGON | he burns your homework and your bed
eyes | HAVE LASER EYES | blinking is dangerous || wind_face | BLOW LIKE A STORM | don't ever sneeze
unlocked | OPEN ANY LOCK | alarms ring every time || mobile_phone | CONTROL ANY SCREEN | only to show cat videos
rainbow | CHANGE THE COLOR OF ANYTHING | it all turns pink || hammer | FIX ANYTHING | something else breaks
smiling_face_with_sunglasses | ALWAYS BE LUCKY | your friends get your bad luck || trophy | WIN EVERY GAME | nobody plays with you anymore
sun | MAKE IT DAY ANYTIME | roosters follow you everywhere || crescent_moon | MAKE IT NIGHT ANYTIME | the owls blame you
magnet | ATTRACT ANY METAL | forks fly at you at dinner || umbrella | NEVER GET WET | you can't take a shower
musical_notes | MAKE ANYONE DANCE | you dance too || sleeping_face | MAKE ANYONE SLEEP | they snore like trucks
seedling | GROW PLANTS IN 1 SECOND | also in your ears || gem_stone | TURN STONES INTO GEMS | they melt after an hour
FOOD
pizza | FREE PIZZA FOR LIFE | always with pineapple and fish || hamburger | FREE BURGERS FOR LIFE | always cold
ice_cream | EAT ONLY DESSERTS | broccoli flavored || french_fries | EAT ONLY SALTY FOOD | never any drinks with it
hot_pepper | EVERYTHING IS SPICY | even water || candy | EVERYTHING IS SWEET | even soup and steak
cook | A PRIVATE CHEF | he cries if you don't finish || shopping_cart | FREE GROCERIES | only things that start with B
chocolate_bar | A CHOCOLATE HOUSE | it's always summer || cheese_wedge | A CHEESE CAR | mice drive behind you
spaghetti | EAT PASTA EVERY DAY | with your hands || sushi | EAT SUSHI EVERY DAY | with a fork made of ice
popcorn | FREE SNACKS AT THE MOVIES | you can't stop crunching || hot_beverage | FREE HOT CHOCOLATE | it's always too hot
doughnut | A GIANT DONUT | the hole is most of it || birthday_cake | A CAKE EVERY DAY | you must sing to it first
lemon | DRINK LEMON JUICE EVERY MORNING | no sugar allowed || onion | EAT AN ONION LIKE AN APPLE | right before a date
taco | TACOS EVERY MEAL | they always fall apart || pancakes | PANCAKES EVERY MEAL | you eat standing up
soft_ice_cream | ICE CREAM THAT NEVER MELTS | it tastes like cardboard || pizza | PIZZA THAT NEVER ENDS | you can't leave the table
carrot | EAT ONLY RAW FOOD | rabbits judge you || cooking | EAT ONLY BURNT FOOD | the alarm rings each time
glass_of_milk | A MILK FOUNTAIN | in your bedroom || honey_pot | A HONEY SHOWER | the bees heard about it
banana | A BANANA PHONE THAT WORKS | it gets brown in 3 days || watermelon | A WATERMELON HELMET | flies love it
egg | FIND A GOLDEN EGG | the chicken wants it back || coconut | LIVE ON A COCONUT ISLAND | they fall at night
sandwich | THE BEST SANDWICH EVER | someone already took a bite || curry_rice | THE BEST CURRY EVER | you wear a white shirt
fork_and_knife | EAT WITH GIANT SPOONS | your mouth is still small || cup_with_straw | DRINK FROM A TINY STRAW | even milkshakes
fried_shrimp | EAT A FRIED SPIDER | it winks at you || snail | EAT A SNAIL | he had a name
cookie | GRANDMA'S COOKIES EVERY DAY | she asks 100 questions || bento_box | A SURPRISE LUNCH EVERY DAY | it moves sometimes
garlic | ALWAYS SMELL LIKE GARLIC | you can't smell it, others can || cheese_wedge | ALWAYS SMELL LIKE OLD CHEESE | dogs adore you
bubble_tea | UNLIMITED BUBBLE TEA | the straw is always missing || shaved_ice | UNLIMITED ICE SLUSH | brain freeze every sip
strawberry | EAT ONLY RED FOOD | ketchup counts as soup || cucumber | EAT ONLY GREEN FOOD | no, not green candy
steaming_bowl | EAT ONLY SOUP | with chopsticks || cookie | EAT ONLY CRUMBS | the birds are angry
peach | EAT ONLY FRUIT | the bees move in with you || cut_of_meat | A BARBECUE EVERY DAY | the smoke always picks you
DAILY LIFE
money_bag | 1 MILLION TODAY | in tiny coins || coin | 100 EVERY DAY FOREVER | you must dance to get it
house | A HUGE HOUSE | there's only one bathroom, outside || automobile | A SUPERCAR | the horn never stops
mobile_phone | NO PHONE FOR A YEAR | everybody texts you anyway || television | NO MOVIES FOR A YEAR | friends spoil them all
backpack | NO SCHOOL OR WORK ON MONDAYS | Sundays don't exist now || beach_with_umbrella | 6 MONTHS OF VACATION | always at your neighbor's place
alarm_clock | WAKE UP AT 5 AM EVERY DAY | a trumpet wakes you up || crescent_moon | GO TO BED AT 7 PM | the neighbors party at 8
shower | ONLY COLD SHOWERS | with ice cubes || bathtub | ONLY BATHS | somebody used the water before
socks | ALWAYS WET SOCKS | also in bed || coat | A COAT YOU CAN'T TAKE OFF | it's 40 degrees outside
speaking_head | SAY EVERYTHING YOU THINK | to the person's face || muted_speaker | NEVER SPEAK AGAIN | you hum when you're nervous
crying_face | CRY WHEN YOU'RE HAPPY | a lot || face_with_tears_of_joy | LAUGH WHEN YOU'RE SAD | very loudly
top_hat | WEAR A GIANT HAT EVERY DAY | birds live in it || clown_face | WEAR CLOWN SHOES EVERY DAY | they squeak
dog_face | OWN 20 DOGS | one toilet break each, at 3 am || cat_face | OWN 20 CATS | they all want the same chair
star | BE FAMOUS | for falling on stage || money_with_wings | BE RICH | nobody believes you
baby | BE 5 YEARS OLD AGAIN | you go to bed at 7 || old_man | BE 80 AND WISE | your knees predict the rain
toothbrush | LOSE ALL YOUR KEYS | they were in your hand || mobile_phone | PHONE ALWAYS AT 5% | the charger is too short
musical_note | HEAR THE SAME SONG FOREVER | it's the baby one || muted_speaker | NEVER HEAR MUSIC AGAIN | you still dance
scissors | A BAD HAIRCUT EVERY WEEK | picked by your brother || paintbrush | GREEN HAIR FOREVER | frogs follow you
bus | ALWAYS MISS THE BUS | the driver waves at you || person_walking | WALK EVERYWHERE | backwards
bed | THE SOFTEST BED EVER | you can't get out of it || couch_and_lamp | THE BEST COUCH EVER | guests never leave
envelope | READ ALL OLD LETTERS OF YOUR PARENTS | you can't unread them || mobile_phone | SHOW YOUR PHONE TO YOUR PARENTS | they scroll up
snowman | WINTER ALL YEAR | your heater is broken || sun | SUMMER ALL YEAR | with all the mosquitoes
wrapped_gift | A SMALL GIFT EVERY DAY | it's always socks || party_popper | A HUGE PARTY EVERY YEAR | you clean up alone
trumpet | PLAY THE TRUMPET PERFECTLY | only at 4 am || microphone | SING PERFECTLY | only in the shower
glasses | LOSE YOUR GLASSES EVERY DAY | they were on your head || umbrella | FORGET YOUR UMBRELLA EVERY DAY | it only rains on those days
robot | A ROBOT THAT CLEANS EVERYTHING | it throws away your favorite things || cook | A ROBOT THAT COOKS EVERYTHING | it only knows cabbage
hourglass_done | DAYS WITH 30 HOURS | 6 more hours of homework || bed | NIGHTS WITH 12 HOURS | your alarm didn't get the news
WILD ADVENTURES
milky_way | LIVE ON MARS | the wifi takes 20 minutes || water_wave | LIVE UNDER THE SEA | your neighbor is a shark
desert_island | ALONE ON AN ISLAND | with one very chatty parrot || snow-capped_mountain | ALONE ON A MOUNTAIN | with a snoring bear
sauropod | VISIT THE DINOSAURS | without a car || robot | VISIT THE YEAR 3000 | robots ask for your password
lion | HUG A LION | it's lunch time || shark | SWIM WITH SHARKS | you forgot you had a nosebleed
ghost | SLEEP IN A HAUNTED HOUSE | the ghost wants to talk || tent | SLEEP IN THE JUNGLE | your tent has a hole
roller_coaster | THE TALLEST ROLLER COASTER | it stops at the top || parachute | JUMP FROM A PLANE | the instructor is new here
pirate_flag | BE A PIRATE | you get seasick || ninja | BE A NINJA | your shoes squeak
castle | LIVE IN A CASTLE | 300 stairs to the kitchen || ship | LIVE ON A BOAT | the captain sings all night
volcano | WALK ON A VOLCANO | it just burped || ice | WALK ON A FROZEN LAKE | you hear a crack
trophy | WIN THE OLYMPICS | in slow walking || crown | BE KING FOR A DAY | the people are angry
bear | FIGHT 1 GIANT DUCK | it knows karate || duck | FIGHT 100 TINY BEARS | they have a plan
globe_showing_americas | TRAVEL THE WORLD | by bicycle || hourglass_done | TRAVEL IN TIME | you can't choose the date
flying_saucer | MEET ALIENS | they think you're the pet || unicorn | MEET A UNICORN | it's allergic to you
bat | SPEND A NIGHT IN A CAVE | something is breathing || cityscape | SPEND A NIGHT ON A ROOFTOP | it's very windy
person_surfing | SURF A GIANT WAVE | you can't swim || snowboarder | SKI DOWN A MOUNTAIN | trees don't move for you
horse_face | CROSS THE DESERT ON A HORSE | he only walks at night || camel | CROSS THE DESERT ON A CAMEL | he spits when he's bored
detective | SOLVE A MYSTERY | you are the main suspect || gem_stone | FIND A TREASURE | the map is upside down
racing_car | DRIVE A RACE CAR | no brakes || small_airplane | FLY A PLANE | the manual is in Latin
circus_tent | JOIN THE CIRCUS | you clean up after elephants || movie_camera | STAR IN A MOVIE | you play the tree
spider | A ROOM FULL OF SPIDERS | for 1 minute, no lights || snake | A ROOM FULL OF SNAKES | for 1 minute, no shoes
key | A KEY TO ANY DOOR | you never know what's behind || world_map | A MAP TO ANYWHERE | you must go on foot
wolf | HOWL WITH WOLVES | they correct your accent || owl | LIVE WITH OWLS | they party at 3 am
bicycle | CYCLE ACROSS A CONTINENT | the seat is made of wood || sailboat | SAIL ACROSS AN OCEAN | there is no wind this month
snowman | A NIGHT IN AN IGLOO | the heater is on || cactus | A NIGHT IN THE DESERT | you brought a wool sweater
telescope | DISCOVER A PLANET | it's named after your cousin || sauropod | FIND A LIVING DINOSAUR | it followed you home
balloon | FLY AWAY WITH BALLOONS | here come the birds || ferris_wheel | LIVE ON A FERRIS WHEEL | it never stops
"""


def _lire():
    out, theme = [], ""
    for l in _B.strip().splitlines():
        if "|" not in l:
            theme = l
            continue
        a, b = (tuple(x.strip() for x in c.split("|")) for c in l.split("||"))
        out.append((theme, a, b))
    return out


CHOIX = _lire()
