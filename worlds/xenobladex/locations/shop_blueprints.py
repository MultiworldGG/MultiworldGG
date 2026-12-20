from . import Loc as Data

# flake8: noqa
# https://xenoblade.github.io/xbx/bdat/common_local_us/ITM_Blueprint.html
shop_blueprints_data: list[Data] = [
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Sword", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Slair II", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Sword II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Blades", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Ralzes", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Blades II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Knife III", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Riv", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Knife II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Paive", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Shield", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Advanced Archetype Paive", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Spear", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Parce", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Spear II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Fulge", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Saber", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Fulge II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Assault Rifle III", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Avagar", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Assault Rifle II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Dual Guns", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Gemels", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Dual Guns II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Lastyr II", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Raygun", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Lastyr III", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Machine", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Repethe", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Machine II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Sniper Rifle", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Retic", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Archetype Sniper Rifle II", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Pristine Claw, Poisonous Needle, Insect Jaw
Data("Archetype Psylans", rules=["Blade License", "FNet", "Lvl 7"], depends=["Chapter 1"]),
# Telethia Mirror, Xiphias Mine Egg, Thick Cinicula Horn
Data("Archetype Launchers", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("Advanced Archetype Psylans", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Following armor is unlocked from milsaardi enemy drops
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Glaive", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Glaive II", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Twins", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Watxes", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Edges II", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Edges", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Pokepoke", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Iyst", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Iyst II", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Haven", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Haven II", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Thudclang", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Bolide", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Original Jyth", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Lance", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Lightblade", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Dagahn's Adamant Band, Goetia's Black Heel, Obsidian Fragment, Giant Cinicula Jaw, Progen Hoof Seal
Data("Masterstroke Lightblade II", rules=["Blade License", "FNet", "Lvl 49"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Assailer", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells, "Lvl 30"
Data("Masterstroke R3idrifle", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Dyads", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Dyads III", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Dyads II", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Bangbangs", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Masterstroke Sidearm", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Strobe", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Crank", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Ratatatta", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Ziyse", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Trigger", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Thwipper", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Masterstroke Deadsight", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Masterstroke Deadsight II", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Saboteurs", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Fwooshers", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Ryyz's Silver Piercings, Goetia's Black Heel, Quality Scale, Hidden Cantor Hoard, Active Cells
Data("Original Zorcyes", rules=["Blade License", "FNet", "Lvl 90"], depends=["Chapter 8"]),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("3276", valid=False),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("3277", valid=False),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("3278", valid=False),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("3279", valid=False),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("3280", valid=False),
# Telethia Stem Cell, Infinite Telethia Pen, Telethia Mirror, Levitath Sun Bead
Data("3281", valid=False),
# Telethia Mirror, Vibrant Plume, Quality Pelt, Supple Leather, Fleecy Fur
Data("Six Stars Ritual Bodywear", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Mirror, Vibrant Plume, Quality Pelt, Supple Leather, Fleecy Fur
Data("Six Stars Ritual Band R", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Mirror, Vibrant Plume, Quality Pelt, Supple Leather, Fleecy Fur
Data("Six Stars Ritual Band L", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Mirror, Vibrant Plume, Quality Pelt, Supple Leather, Fleecy Fur
Data("Six Stars Ritual Legwear", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Emerald, Telethia Stem Cell, Metal Xeno Chain, Warrior Race's Seal
Data("Supercivilization Attire", rules=["Blade License", "FNet", "Lvl 39"], depends=["Chapter 3"]),
# Telethia Emerald, Telethia Stem Cell, Metal Xeno Chain, Warrior Race's Seal
Data("Elite Supercivilization Attire", rules=["Blade License", "FNet", "Lvl 39"], depends=["Chapter 3"]),
# Infinite Telethia Pen, Telethia Mirror, Mephite Ear Hair, Sharp Ear
Data("Black Bunnyband", rules=["Blade License", "FNet", "Lvl 30"], depends=["Chapter 3"]),
# Telethia Emerald, Telethia Stem Cell, Metal Xeno Chain, Levitath Feather
Data("Red Bunnyband", rules=["Blade License", "FNet", "Lvl 43"], depends=["Chapter 3"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("White Bunnyband", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnytop", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnycuff R", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnycuff L", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnyhoppers", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnybod", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnylink R", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Telethia Ring, Telethia Emerald, Telethia Stem Cell, Ryyz's Silver Piercings, Lucky Rainbow Whisk, Fleecy Fur
Data("Bunnylink L", rules=["Blade License", "FNet", "Lvl 31"], depends=["Chapter 8"]),
# Following armor is unlocked after chapter 12
# Silver Yggralith Nut, Slimy Tongue, Broken Pincer
Data("Reginal Comm", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Silver Yggralith Nut, Slimy Tongue, Broken Pincer
Data("Reginal Plastron", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Silver Yggralith Nut, Slimy Tongue, Broken Pincer
Data("Reginal Bangle R", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Silver Yggralith Nut, Slimy Tongue, Broken Pincer
Data("Reginal Bangle L", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Silver Yggralith Nut, Slimy Tongue, Broken Pincer
Data("Reginal Cords", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Golden Yggralith Nut, Silver Yggralith Nut, Ornate Progen Horn
Data("Regal Comm", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Golden Yggralith Nut, Silver Yggralith Nut, Ornate Progen Horn
Data("Regal Plastron", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Golden Yggralith Nut, Silver Yggralith Nut, Ornate Progen Horn
Data("Regal Bangle R", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Golden Yggralith Nut, Silver Yggralith Nut, Ornate Progen Horn
Data("Regal Bangle L", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Golden Yggralith Nut, Silver Yggralith Nut, Ornate Progen Horn
Data("Regal Cords", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone
Data("Infinite Comm", rules=["Blade License", "FNet", "Lvl 60"], depends=["Chapter 12"]),
# Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone
Data("Infinite Plastron", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone
Data("Infinite Bangle R", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone
Data("Infinite Bangle L", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone
Data("Infinite Cords", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Golden Yggralith Heart, Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone, Unlucky Black Whisker
Data("True Comm", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Golden Yggralith Heart, Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone, Unlucky Black Whisker
Data("True Plastron", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Golden Yggralith Heart, Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone, Unlucky Black Whisker
Data("True Bangle R", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Golden Yggralith Heart, Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone, Unlucky Black Whisker
Data("True Bangle L", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Golden Yggralith Heart, Yggralith Gold, Noble Yggralith Scale, Dagahn's Adamant Band, Fossilized Bone, Unlucky Black Whisker
Data("True Cords", rules=["Blade License", "FNet", "Lvl 65"], depends=["Chapter 12"]),
# Dialek Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SRM-USP140SA Hexad-Partican", rules=["Blade License", "Miranium 10", "Lvl 54"], depends=["Two Peas in a Pod"]),
# Tempus Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SRM-USP160SA Hexad-Partican", rules=["Blade License", "Miranium 20", "Lvl 54"], depends=["Chapter 9", "Two Peas in a Pod"]),
# Libertas Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SRM-USP180SA Hexad-Partican", rules=["Blade License", "Miranium 30", "Lvl 54"], depends=["Chapter 12", "Two Peas in a Pod"]),
# Dialek Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SRM-USP240SA Zenith-Cannon", rules=["Blade License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Tempus Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SRM-USP260SA Zenith-Cannon", rules=["Flight Module", "Miranium 20", "Lvl 54", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SRM-USP280SA Zenith-Cannon", rules=["Blade License", "Miranium 30", "Lvl 54"], depends=["Chapter 12", "The Nopon Heir"]),
# Dialek Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SRM-USP340GG Zweihand-Q", rules=["Blade License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Tempus Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SRM-USP360GG Zweihand-Q", rules=["Blade License", "Miranium 20", "Lvl 54", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SRM-USP380GG Zweihand-Q", rules=["Blade License", "Miranium 30", "Lvl 54"], depends=["Chapter 12", "To Serve Nopon"]),
# Dialek Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SRM-USP440ME Trident-Anchor", rules=["Blade License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Tempus Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SRM-USP460ME Trident-Anchor", rules=["Blade License", "Miranium 20", "Lvl 54", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SRM-USP480ME Trident-Anchor", rules=["Blade License", "Miranium 30", "Lvl 54"], depends=["Chapter 12", "The Lurker"]),
# Dialek Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SSM-USP540GG Electric-Flood", rules=["Blade License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Tempus Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SSM-USP560GG Electric-Flood", rules=["Blade License", "Miranium 20", "Lvl 54", "Mechanical 5"], depends=["Chapter 9", "Divine Roost"]),
# Libertas Glyph, Eerie Lightning Tentacle, Damask Metal, All-Purpose Plug
Data("SSM-USP580GG Electric-Flood", rules=["Blade License", "Miranium 30", "Lvl 54"], depends=["Chapter 12", "Fitting In"]),
# Dialek Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SSM-USP640ME Voltaic-Tusk", rules=["Blade License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Tempus Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SSM-USP660ME Voltaic-Tusk", rules=["Blade License", "Miranium 20", "Lvl 54", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Eerie Lightning Tentacle, Damask Metal, Tempered Blade Module
Data("SSM-USP680ME Voltaic-Tusk", rules=["Blade License", "Miranium 30", "Lvl 54"], depends=["Chapter 12", "Slovitys Revenge"]),
# Dialek Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP740SA Antimatter-R", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP760SA Antimatter-R", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP780SA Antimatter-R", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Serial Thriller"]),
# Dialek Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SRM-USP840SA G-Piledriver", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SRM-USP860SA G-Piledriver", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SRM-USP880SA G-Piledriver", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Mia Is Missing!"]),
# Dialek Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP940GG Dragoon-Lance", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP960GG Dragoon-Lance", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP980GG Dragoon-Lance", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Plans of Attack"]),
# Dialek Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SRM-USP1040GG Drone-Storm", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SRM-USP1060GG Drone-Storm", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SRM-USP1080GG Drone-Storm", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Fathers and Sons"]),
# Dialek Glyph, Laser Light, Octopus Board, Quality Crank
Data("SSM-USP1140SA Deus-Crusher", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Quality Crank
Data("SSM-USP1160SA Deus-Crusher", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Quality Crank
Data("SSM-USP1180SA Deus-Crusher", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Lionhearted"]),
# Dialek Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SSM-USP1240ME Barrage-Cloak", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SSM-USP1260ME Barrage-Cloak", rules=["Blade License", "Miranium 20", "Lvl 42", "Biological 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SSM-USP1280ME Barrage-Cloak", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "A Present for Hope"]),
# Dialek Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP1340SA Detonation-F", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP1360SA Detonation-F", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 5"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Quality Crank
Data("SRM-USP1380SA Detonation-F", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Brotherly Love"]),
# Dialek Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SSM-USP1440SA Megaflame-B", rules=["Blade License", "Miranium 10", "Lvl 42"], depends=["Chapter 12"]),
# Tempus Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SSM-USP1460SA Megaflame-B", rules=["Blade License", "Miranium 20", "Lvl 42", "Mechanical 4"], depends=["Chapter 9"]),
# Libertas Glyph, Laser Light, Octopus Board, Qmoevan Capacitor
Data("SSM-USP1480SA Megaflame-B", rules=["Blade License", "Miranium 30", "Lvl 50"], depends=["Chapter 12", "Definian Downfall"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Crimson Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("91", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Crimson Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Formula Zero", rules=["Skell License", "Miranium 10", "Lvl 74"], depends=["Chapter 12"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Jet-Black Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("118", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Jet-Black Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Urban Lincoln", rules=["Skell License", "Miranium 10", "Lvl 65"], depends=["Chapter 12"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Golden Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("152", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Golden Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Verus Cain", rules=["Skell License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Silver Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("186", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Silver Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Lailah Queen", rules=["Skell License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Crimson Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("220", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Crimson Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Inferno Skydon", rules=["Skell License", "Miranium 10", "Lvl 74"], depends=["Chapter 12"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Jet-Black Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("251", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Jet-Black Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Mastema Reaper", rules=["Skell License", "Miranium 10", "Lvl 65"], depends=["Chapter 12"]),
# Vasara War Medal, Crude Neilnail Mask, Xe-dom Golden Crest, Ancient Armor, Advanced Chamber,  Xe-dom Hand
Data("282", valid=False),
# Rexoskell Sucker, Crude Neilnail Mask, Xe-dom Golden Crest, Ancient Armor, Advanced Crank,  Xe-dom Hand
Data("Amdusias Hades", rules=["Skell License", "Miranium 10", "Lvl 54"], depends=["Chapter 12"]),
# Golden Armor, Crude Neilnail Mask, Xe-dom Silver Crest, Seidr Control Device, Advanced Core, Upgraded Lens
Data("284", valid=False),
# Libertas Glyph, Crude Neilnail Mask, Xe-dom Silver Crest, Seidr Control Device, Advanced Core, Upgraded Lens
Data("Ares 70", rules=["Skell License", "Miranium 50", "Lvl 50"], depends=["Chapter 12"]),
# Golden Yggralith Heart, Silver Vita Core, Crude Neilnail Mask, Seidr Control Device, Advanced Core, Upgraded Lens
Data("Ares 90", rules=["Skell License", "Miranium 100", "Lvl 60"], depends=["Chapter 12"]),
# Hidden Cantor Hoard, Galaxial Jewel, Multi-Wire
Data("Police", rules=["Skell License", "Miranium 10"], depends=["Chapter 1", "Climbing the Ladder"]),
# Advanced Thruster, New Cylinder, Standard Sensor Part
Data("Dozer", rules=["Skell License", "Miranium 10"], depends=["Chapter 1", "Bozes Ignorance"]),
# Seidr Control Device, Obsidian Cluster, Reinforced Crank
Data("Excavator", rules=["Skell License", "Miranium 10"], depends=["Chapter 1", "Rapid Misfire"]),
# Golden Stabilizer, Rainbow Metal, Standard Coil
Data("Delta Bliss", rules=["Miranium 10"], depends=["Chapter 1", "Yelvs Partner"]),
]
