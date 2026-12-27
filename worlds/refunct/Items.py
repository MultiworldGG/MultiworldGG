import typing

from BaseClasses import Item, ItemClassification
from .Locations import number_platforms_per_cluster, cube_clusters, pipe_clusters, lift_clusters, jumppad_clusters

class ItemData(typing.NamedTuple):
    code: typing.Optional[int]
    classification: ItemClassification


class RefunctItem(Item):
    game: str = "Refunct"
    button_nr: int


item_table = {f"Cluster {i}": ItemData(10000000 + i, ItemClassification.progression) for i in range(1, 32)}
item_table["Grass"] = ItemData(9999999, ItemClassification.progression_deprioritized_skip_balancing) 
item_table["Starting Platform"] = ItemData(9999998, ItemClassification.filler) 
item_table["Goal Location"] = ItemData(9999997, ItemClassification.progression)
item_table[":)"] = ItemData(9999996, ItemClassification.filler)

item_table["Ledge Grab"] = ItemData(9999990, ItemClassification.progression | ItemClassification.useful)
item_table["Progressive Wall Jump"] = ItemData(9999991, ItemClassification.progression | ItemClassification.useful)
item_table["Swim"] = ItemData(9999992, ItemClassification.progression | ItemClassification.useful)
item_table["Jump Pads"] = ItemData(9999993, ItemClassification.progression)
item_table["Pipes"] = ItemData(9999994, ItemClassification.progression)
item_table["Lifts"] = ItemData(9999995, ItemClassification.progression)

item_table["Red Cubes Bag"] = ItemData(9999989, ItemClassification.progression)
item_table["Green Cubes Bag"] = ItemData(9999988, ItemClassification.progression)

item_table["Flower"] = ItemData(9999981, ItemClassification.filler)

item_table["Vanilla Minigame"] = ItemData(9999980, ItemClassification.progression)
item_table["Seeker Minigame"] = ItemData(9999970, ItemClassification.progression)
item_table["Button Galore Minigame"] = ItemData(9999960, ItemClassification.progression)
item_table["OG Randomizer Minigame"] = ItemData(9999950, ItemClassification.progression)

item_table["Block Brawl Minigame Reds"] = ItemData(9999941, ItemClassification.progression)
item_table["Block Brawl Minigame Blues"] = ItemData(9999942, ItemClassification.progression)
item_table["Block Brawl Minigame Greens"] = ItemData(9999943, ItemClassification.progression)
item_table["Block Brawl Minigame Yellows"] = ItemData(9999944, ItemClassification.progression)

item_table["Climb Line Minigame"] = ItemData(9999931, ItemClassification.progression)
item_table["Climb Spiral Minigame"] = ItemData(9999932, ItemClassification.progression)
item_table["Climb Chaos Minigame"] = ItemData(9999933, ItemClassification.progression)
item_table["Climb Narrow Minigame"] = ItemData(9999934, ItemClassification.progression)

item_table["Block Blub Minigame Reds"] = ItemData(9999921, ItemClassification.progression)
item_table["Block Blub Minigame Blues"] = ItemData(9999922, ItemClassification.progression)
item_table["Block Blub Minigame Greens"] = ItemData(9999923, ItemClassification.progression)
item_table["Block Blub Minigame Yellows"] = ItemData(9999924, ItemClassification.progression)

item_table["Refunct Mountain Minigame"] = ItemData(9999910, ItemClassification.progression)
item_table["Rando Mountain Minigame"] = ItemData(9999911, ItemClassification.progression)

item_table["Funny Bridge Game Minigame"] = ItemData(9999900, ItemClassification.progression)
item_table["Clique: Button Activation"] = ItemData(9999901, ItemClassification.progression)
item_table["Clique: Feeling of Satisfaction"] = ItemData(9999902, ItemClassification.filler)

item_table["Custom Minigame"] = ItemData(9999890, ItemClassification.progression)
item_table["Defunct Minigame"] = ItemData(9999880, ItemClassification.progression)
item_table["Defunct Rando Minigame"] = ItemData(9999870, ItemClassification.progression)

item_table["Relocate Minigame"] = ItemData(9999860, ItemClassification.progression)

item_table["Object Rando Objects"] = ItemData(9999850, ItemClassification.progression)

item_table["Memory of a Bird Minigame"] = ItemData(9999840, ItemClassification.progression)

item_table["Trollfunct Minigame"] = ItemData(9999830, ItemClassification.progression)


# for i in range(0, 101):
#     item_table[f"DEBUGA {i}"] = ItemData(20000000 + i, ItemClassification.filler)
#     item_table[f"DEBUGB {i}"] = ItemData(30000000 + i, ItemClassification.filler)
#     item_table[f"DEBUGC {i}"] = ItemData(40000000 + i, ItemClassification.filler)
#     item_table[f"DEBUGD {i}"] = ItemData(50000000 + i, ItemClassification.filler)
# item_table[f"Disable Wall Ledge"] = ItemData(60000000, ItemClassification.filler)
# item_table[f"Enable One Wall"] = ItemData(60000001, ItemClassification.filler)
# item_table[f"Disable Swim"] = ItemData(60000005, ItemClassification.filler)
# item_table[f"Disable Jumppads"] = ItemData(60000010, ItemClassification.filler)
# item_table[f"DEBUG Goal"] = ItemData(60000015, ItemClassification.filler)

item_table[f"Dark Skies"] = ItemData(9999001, ItemClassification.filler)
item_table[f"No Skylight"] = ItemData(9999002, ItemClassification.filler)
item_table[f"Starry Sky"] = ItemData(9999006, ItemClassification.filler)
item_table[f"Red Sky"] = ItemData(9999007, ItemClassification.filler)
item_table[f"Hurricane"] = ItemData(9999008, ItemClassification.filler)
item_table[f"Slo-mo Trap"] = ItemData(9999003, ItemClassification.trap)
item_table[f"Fast-mo Trap"] = ItemData(9999004, ItemClassification.trap)
item_table[f"Blurrrgh Trap"] = ItemData(9999009, ItemClassification.trap)
item_table[f"Ascend Trap"] = ItemData(9999010, ItemClassification.trap)
item_table[f"Depthless Trap"] = ItemData(9999011, ItemClassification.trap)

english_flowers = [
    "Rose",
    "Tulip",
    "Sunflower",
    "Lily",
    "Orchid",
    "Gerbera Daisy",
    "Carnation",
    "Hydrangea",
    "Peony",
    "Chrysanthemum",
]
latin_flowers = [
    "Rosa",
    "Tulipa",
    "Helianthus annuus",
    "Lilium",
    "Orchidaceae",
    "Gerbera jamesonii",
    "Dianthus caryophyllus",
    "Hydrangea macrophylla",
    "Paeonia",
    "Chrysanthemum indicum",
]

english_grasses = [
    "Fine fescue",
    "Tall fescue",
    "Kentucky bluegrass",
    "Perennial ryegrass",
    "Bermuda grass",
    "Centipede grass",
    "St. Augustine grass",
    "Zoysia grass",
    "Bahiagrass",
    "Buffalo grass",
    "Blue fescue grass",
    "Little bluestem",
    "Shenandoah switchgrass",
    "Purple fountain grass",
    "Pink muhly grass",
    "Zebra grass",
    "Maiden grass",
    "Pampas grass",
    "Blue oat grass",
    "Feather reed grass",
    "Mexican feather grass",
]
latin_grasses = [
    "Festuca rubra",
    "Festuca arundinacea",
    "Poa pratensis",
    "Lolium perenne",
    "Cynodon dactylon",
    "Eremochloa ophiuroides",
    "Stenotaphrum secundatum",
    "Zoysia japonica",
    "Paspalum notatum",
    "Bouteloua dactyloides",
    "Festuca glauca",
    "Schizachyrium scoparium",
    "Panicum virgatum Shenandoah",
    "Pennisetum setaceum Rubrum",
    "Muhlenbergia capillaris",
    "Miscanthus sinensis Zebrinus",
    "Miscanthus sinensis",
    "Cortaderia selloana",
    "Helictotrichon sempervirens",
    "Calamagrostis x acutiflora",
    "Nassella tenuissima",
]

for i, flower in enumerate(english_flowers + latin_flowers, start=1):
    item_table[flower] = ItemData(9080000 + i, ItemClassification.filler)

for i, grass in enumerate(english_grasses + latin_grasses, start=1):
    item_table[grass] = ItemData(9090000 + i, ItemClassification.progression_deprioritized_skip_balancing)

item_groups = {
    "Block Brawl Cubes": {
        "Block Brawl Minigame Reds",
        "Block Brawl Minigame Blues",
        "Block Brawl Minigame Greens",
        "Block Brawl Minigame Yellows",
    },
    "Block Blub Cubes": {
        "Block Blub Minigame Reds",
        "Block Blub Minigame Blues",
        "Block Blub Minigame Greens",
        "Block Blub Minigame Yellows",
    },
    "Cubes Bags": {
        "Red Cubes Bag",
        "Green Cubes Bag",
    },
    "Clusters": {
        f"Cluster {i}" for i in range(1, 32) 
    },
    "Minigames": {
        "Vanilla Minigame",
        "Seeker Minigame",
        "Button Galore Minigame",
        "OG Randomizer Minigame",
        "Block Brawl Minigame Reds",
        "Block Brawl Minigame Blues",
        "Block Brawl Minigame Greens",
        "Block Brawl Minigame Yellows",
        "Climb Line Minigame",
        "Climb Spiral Minigame",
        "Climb Chaos Minigame",
        "Climb Narrow Minigame",
        "Block Blub Minigame Reds",
        "Block Blub Minigame Blues",
        "Block Blub Minigame Greens",
        "Block Blub Minigame Yellows",
        "Refunct Mountain Minigame",
        "Rando Mountain Minigame",
        "Custom Minigame",
        "Defunct Minigame",
        "Defunct Rando Minigame",
        "Relocate Minigame",
        "Memory of a Bird Minigame",
        "Trollfunct Minigame",
    },
    "Abilities": {
        "Ledge Grab",
        "Progressive Wall Jump",
        "Swim",
        "Jump Pads",
        "Pipes",
        "Lifts",
    },
    "Flowers": set(["Flower"] + english_flowers + latin_flowers),
    "Grasses": set(["Grass"] + english_grasses + latin_grasses),
}
