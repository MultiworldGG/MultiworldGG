from worlds.AutoWorld import WebWorld, World
from BaseClasses import Region, Tutorial, ItemClassification, Item, Location, LocationProgressType
from rule_builder.rules import Has
from .options import BallOptions, MAX_LEVEL
GAME = "Archipelaballs"

class WebBalls(WebWorld):
	setup_en = Tutorial(
		tutorial_name = "Multiworld Setup Guide",
		description = "A guide to playing Archipelaballs",
		language = "English",
		file_name = "setup_en.md",
		link = "setup/en",
		authors = ["StellatedCUBE"]
	)

	tutorials = [setup_en]
	game_info_languages = ["en"]
	rich_text_options_doc = True

class Ball(Item):
	game = GAME

class Row(Location):
	game = GAME

class Archipelaballs(World):
	'''A mobile game for Archipelago similar to Ketchapp's "Ballz"'''
	game = GAME
	web = WebBalls()
	options_dataclass = BallOptions
	item_name_to_id = {'ball': 1}
	location_name_to_id = {
		'Row %d' % i: i
		for i in range(2, MAX_LEVEL)
	}
	ut_can_gen_without_yaml = True

	def get_filler_item_name(self):
		return 'filler'

	def create_item(self, name = None):
		return Ball('ball', ItemClassification.filler if name == 'filler' else ItemClassification.progression_deprioritized, 1, self.player)
	
	def generate_early(self):
		if getattr(self.multiworld, "generation_is_fake", False):
			self.options.force_local_or_filler_percent.value = 0
			self.options.target_score.value = getattr(self.multiworld, "re_gen_passthrough", {}).get(GAME, {}).get('t', MAX_LEVEL)
	
	def create_regions(self):
		region = Region("Menu", self.player, self.multiworld)
		self.multiworld.regions.append(region)

		self.rows = []
		for i in range(2, self.options.target_score.value):
			row = Row(self.player, 'Row %d' % i, i, region)
			self.rows.append(row);
			region.locations.append(row)
			if i > 4:
				self.set_rule(row, Has('ball', i - max(3, i >> 3)))

		self.set_completion_rule(Has('ball', int(self.options.target_score.value * .9)))
	
	def create_items(self):
		if not self.multiworld.precollected_items[self.player]:
			self.push_precollected(self.create_item())
		for i in range(2, self.options.target_score.value):
			self.multiworld.itempool.append(self.create_item())
	
	def fill_hook(self, ballpool, _, filler, locations):
		li = self.options.target_score.value - 2
		fi = len(filler)
		lfl = round(li * self.options.force_local_or_filler_percent.value / 100)
		ll = round(lfl * li / (li + fi))
		fl = min(lfl - ll, fi >> 1)
		ll = lfl - fl

		sample = self.random.sample([l for l in locations if l.player == self.player], k=lfl)
		for i, location in enumerate(sample):
			if i < fl:
				location.progress_type = LocationProgressType.EXCLUDED
			else:
				for j, item in enumerate(ballpool):
					if item.player == self.player:
						del ballpool[j]
						location.place_locked_item(item)
						locations.remove(location)
						break
	
	def fill_slot_data(self):
		slot_data = {
			'd': self.options.death_link.value,
			't': self.options.target_score.value
		}

		if len(self.multiworld.worlds) > 1:
			slot_data['l'] = hex(sum((row.item.player == self.player) << i for i, row in enumerate(self.rows)))[2:]

		return slot_data
