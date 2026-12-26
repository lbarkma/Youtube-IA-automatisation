"""Vrai ou faux : V/F | émoji | affirmation | explication montrée après la réponse. Que des faits établis et stables."""
from __future__ import annotations

_B = """
ANIMALS
V | octopus | An octopus has three hearts | Two for the gills, one for the body
V | flamingo | Flamingos are born grey | Their food turns them pink
F | bat | Bats are blind | All bats can see, some very well
V | giraffe | A giraffe has as many neck bones as you | Seven, but each one is huge
V | sloth | Sloths can turn green | Tiny algae grow in their fur
F | bear | Polar bears have white skin | Under the fur, their skin is black
V | honeybee | Honey can stay good for centuries | Old honey was found in Egyptian tombs
F | spider | Spiders are insects | They have 8 legs, insects have 6
V | dolphin | Dolphins sleep with half their brain awake | They must keep coming up to breathe
F | whale | Whales are fish | They are mammals and breathe air
V | snail | A snail can have thousands of teeth | They sit on a tiny tongue like a file
F | camel | Camels store water in their humps | The humps are full of fat
V | butterfly | Butterflies taste with their feet | They test a leaf by standing on it
F | penguin | Penguins live at the North Pole | Wild penguins live in the south
V | zebra | Every zebra has its own stripes | Like your fingerprints
F | elephant | Elephants sleep 8 hours every night | Wild ones often sleep only about 2 hours
V | shark | Sharks have no bones | Their skeleton is made of cartilage
F | chicken | Chickens can't fly at all | They can flap up into a tree
V | cat_face | A cat can't taste sugar | Cats lack the sweet taste gene
F | ox | Bulls get angry because of the color red | They react to the moving cape
V | koala | Koalas have fingerprints | They look a lot like human ones
F | frog | Frogs drink through their mouth | They absorb water through the skin
V | crocodile | Crocodiles can't stick out their tongue | It is attached to the bottom of the mouth
F | owl | Owls can turn their head all the way around | They stop at about 270 degrees
V | hippopotamus | A hippo can outrun most people | It reaches about 30 km/h on land
F | rabbit_face | Rabbits should eat mostly carrots | They mainly need hay and grass
HUMAN BODY
V | bone | Babies have more bones than adults | Many bones join as we grow up
F | brain | We only use 10% of our brain | We use all of it
V | nose | You can't breathe and swallow at the same time | A small flap closes your windpipe
F | tooth | Teeth can heal themselves like skin | Enamel never grows back
V | foot | Your feet hold about a quarter of your bones | 52 of the 206 are in your feet
F | drop_of_blood | Blood inside your body is blue | It is always red
V | ear | The smallest bone in your body is in your ear | The stapes is about 3 mm long
F | eye | Reading in the dark destroys your eyes | It only makes them tired
V | red_heart | Your heart beats about 100,000 times a day | That's more than 35 million a year
F | scissors | Shaving makes hair grow back thicker | It only feels that way
V | flexed_biceps | You are a bit taller in the morning | Your spine squeezes down during the day
F | raised_hand | Cracking your knuckles gives you arthritis | Studies found no link
V | woman | Identical twins have different fingerprints | They form before birth, by chance
V | sleeping_face | You can't tickle yourself | Your brain knows it's coming
F | cold_face | You lose most of your heat through your head | About 10%, like any other part
V | eyes | You blink more than 10,000 times a day | About 15 times every minute
F | brain | The left half of the brain controls the left hand | It controls the right side
V | person_running | Your biggest muscle is the one you sit on | It is called gluteus maximus
F | tooth | Adults have 20 teeth | That's for kids, adults have 32
V | lungs | Your left lung is smaller than the right one | It leaves room for the heart
F | baby | Humans are born with kneecaps made of bone | They start as soft cartilage
V | droplet | Your body is more than half water | Around 60% for an adult
F | hot_pepper | Spicy food burns a hole in your tongue | It only tricks your heat sensors
SPACE AND EARTH
V | ringed_planet | A day on Venus is longer than its year | Venus spins extremely slowly
F | full_moon | The Moon makes its own light | It reflects the light of the Sun
V | sun | The Sun is a star | It's just the closest one to us
F | castle | You can easily see the Great Wall from the Moon | It's far too thin to see from there
V | globe_showing_americas | Earth is not perfectly round | It bulges a little at the equator
F | high_voltage | Lightning never strikes the same place twice | Tall towers get hit many times a year
V | desert_island | Antarctica is a desert | It gets almost no rain or snow
F | mountain | The Sahara is the largest desert | Antarctica is bigger
V | volcano | The largest known volcano is on Mars | Olympus Mons is about 22 km high
F | rocket | There is loud noise in space | Sound can't travel in a vacuum
V | water_wave | We have mapped Mars better than our ocean floor | Most of the seabed lacks detailed maps
F | snowflake | Seasons come from our distance to the Sun | They come from the tilt of the Earth
V | ringed_planet | Saturn is light enough to float on water | It is less dense than water
F | star | The North Star is the brightest star at night | Sirius is much brighter
V | world_map | Russia has 11 time zones | It is the largest country in the world
F | desert_island | Australia is smaller than Greenland | It is more than 3 times bigger
V | man_walking | Footprints on the Moon can last millions of years | There is no wind to erase them
F | hole | Black holes suck in everything like a vacuum | From far away, they pull like any star
V | cloud_with_rain | A single cloud can weigh hundreds of tons | The droplets are tiny and spread out
F | sun | Mercury is the hottest planet | Venus is hotter, its air traps heat
V | comet | A comet's tail points away from the Sun | Sunlight and solar wind push it
F | milky_way | Our galaxy has only a few thousand stars | At least 100 billion
V | rainbow | A rainbow is really a full circle | The ground hides the bottom half
V | snow-capped_mountain | Mount Everest is still growing | By a few millimeters every year
F | ice | The North Pole sits on land | It's ice floating on the ocean
FOOD AND THINGS
V | banana | A banana is a berry | For scientists, yes
F | strawberry | A strawberry is a berry | It isn't, for scientists
V | peanuts | Peanuts are not nuts | They grow underground, like beans do
F | tomato | A tomato is a vegetable for scientists | It's a fruit, it has seeds
V | red_apple | Apples float in water | They are about one quarter air
F | carrot | Carrots were always orange | Many old ones were purple or white
V | chocolate_bar | White chocolate has no cocoa powder | Only cocoa butter, milk and sugar
F | potato | Potatoes come from Ireland | They come from South America
V | popcorn | Popcorn pops because of water inside | The steam makes the shell explode
F | coconut | Coconut milk is the water inside the nut | It's made from the white part
V | ice | Ice floats because it's lighter than water | Water expands when it freezes
F | coin | A coin from a skyscraper can kill you | It falls too slowly for that
V | thermometer | The Eiffel Tower grows in summer | Heat makes the metal expand by some cm
F | mirror | Glass is made from ice | It's mostly melted sand
V | pencil | One pencil can draw a line of many kilometers | Up to about 50 km
F | magnet | Magnets attract every metal | Gold, silver and copper don't stick
F | airplane | Airplane toilets empty into the sky | A truck empties them after landing
V | umbrella | Umbrellas were first used against the sun | The name comes from shade
F | high_voltage | Thunder comes before lightning | You see the light first, then hear it
V | lemon | Lemons float but limes often sink | Limes are denser
F | hot_beverage | Coffee beans are beans | They are the seeds of a fruit
F | soccer_ball | A soccer match has 4 quarters | It has 2 halves of 45 minutes
V | bicycle | There are bikes made of bamboo | It's light and very strong
F | musical_keyboard | A piano has 100 keys | A standard piano has 88
"""


def _lire():
    out, theme = [], ""
    for l in _B.strip().splitlines():
        if "|" not in l:
            theme = l
            continue
        v, e, q, exp = (x.strip() for x in l.split("|"))
        out.append({"theme": theme, "vrai": v == "V", "emoji": e, "q": q, "exp": exp})
    return out


FAITS = _lire()
