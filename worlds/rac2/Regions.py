import typing

from BaseClasses import Region, Location
from rule_builder.rules import Has
from .data import Planets
from .data import Items

if typing.TYPE_CHECKING:
    from . import Rac2World


class Rac2Location(Location):
    game: str = "Ratchet & Clank 2"


def create_regions(world: 'Rac2World'):
    # create all regions and populate with locations
    menu = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions.append(menu)

    for planet_data in Planets.LOGIC_PLANETS:
        if planet_data.locations:
            region = Region(planet_data.name, world.player, world.multiworld)
            world.multiworld.regions.append(region)
            menu.connect(region, f'{menu.name} -> {region.name}', Has(Items.coord_for_planet(planet_data.number).name))
            options_dict = world.get_options_as_dict()
            for location_data in planet_data.locations:
                # Don't create the location if there is an "enable_if" clause and it returned False
                if location_data.enable_if is not None and not location_data.enable_if(options_dict):
                    continue
                region.add_locations({location_data.name: location_data.location_id}, Rac2Location)
                location = world.multiworld.get_location(location_data.name, world.player)
                world.set_rule(location, location_data.access_rule)

    # from Utils import visualize_regions
    # visualize_regions(world.multiworld.get_region("Menu", world.player), "my_world.puml")