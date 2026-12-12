"""Plugin system tests.

They need the example plugin (plugins/example, packed to example.mspl) and the
test plugin (plugins/test_everything.mspl) in the plugin folder, e.g.

    MSPLUGINS_DIR=/path/to/folder/with/both pytest worlds/monster_sanctuary/test

Without them these tests are skipped.
"""
import unittest

from test.bases import WorldTestBase

from .. import MonsterSanctuaryWorld
from .. import plugins as msplugins

_ids = {plugin.id for plugin in msplugins.LOADED}
_needs_plugins = unittest.skipUnless({"example", "test_everything"} <= _ids,
                                     "example and test_everything plugins not installed (set MSPLUGINS_DIR)")

CHEST = "(Test) Plugin Room Chest"
REMOVED = "(MP) West Corridor"
REPLACED = "(MP) Tutorial Chest on Ground"


@_needs_plugins
class TestPluginLoading(unittest.TestCase):
    def test_loaded_without_errors(self):
        self.assertEqual([], msplugins.ERRORS)
        example = msplugins.get("example")
        self.assertEqual("1.0.0", example.version)
        self.assertTrue(example.has_mod, "example.mspl carries mod/ExamplePlugin.dll")
        self.assertTrue(msplugins.get("test_everything").archive.is_dir, "a folder .mspl loads too")

    def test_data_package(self):
        self.assertEqual(7000001, MonsterSanctuaryWorld.item_name_to_id["Example Potion Bundle"])
        self.assertEqual(7000101, MonsterSanctuaryWorld.location_name_to_id["(Example) Mountain Path Welcome"])
        self.assertEqual(7100001, MonsterSanctuaryWorld.location_name_to_id[CHEST])
        self.assertIn("Example Potion Bundle", MonsterSanctuaryWorld.item_name_groups["Example Items"])

    def test_options(self):
        fields = MonsterSanctuaryWorld.options_dataclass.type_hints
        self.assertIn("example_welcome_gold", fields)
        self.assertIn("test_plugin_mode", fields)
        self.assertEqual({"example", "test_everything"}, set(fields["disabled_plugins"].valid_keys))
        fields["disabled_plugins"].from_any(["example"]).verify_keys()  # what Generate checks in a yaml

    def test_clashing_plugin_is_skipped(self):
        plugin = msplugins.Plugin(id="clash", name="Clash", version="1", path="clash.mspl")
        plugin.items.append(msplugins.PluginItem("clash", 7000001, "Another Item", msplugins._CLASSIFICATIONS["filler"]))
        with self.assertRaises(msplugins.PluginError):
            msplugins._check_conflicts(plugin, {}, {})


@_needs_plugins
class TestPluginsOn(WorldTestBase):
    game = "Monster Sanctuary"

    def test_locations_and_items(self):
        names = {location.name for location in self.multiworld.get_locations(self.player)}
        self.assertIn(CHEST, names)
        self.assertIn("(Example) Mountain Path Welcome", names)
        self.assertNotIn(REMOVED, names)
        pool = [item.name for item in self.multiworld.itempool]
        self.assertIn("Example Potion Bundle", pool)
        self.assertIn("Test Plugin Key", pool)

    def test_region_connection_and_area_rule(self):
        self.collect_all_but(["Double Jump Boots", "Warm Underwear", "Test Plugin Key"])
        self.assertFalse(self.can_reach_location(CHEST))
        self.collect_by_name(["Double Jump Boots", "Test Plugin Key"])
        self.assertFalse(self.can_reach_location(CHEST), "area entry rule needs Warm Underwear")
        self.collect_by_name(["Warm Underwear"])
        self.assertTrue(self.can_reach_location(CHEST))

    def test_replaced_location_logic(self):
        self.assertFalse(self.can_reach_location(REPLACED))
        self.collect_by_name(["Test Plugin Key"])
        self.assertTrue(self.can_reach_location(REPLACED))

    def test_event_and_start_item(self):
        event = self.multiworld.get_location("Test Plugin Event", self.player)
        self.assertEqual("Test Plugin Event Item", event.item.name)
        self.assertIn("Sanctuary Token", [item.name for item in self.multiworld.precollected_items[self.player]])

    def test_slot_data(self):
        data = self.world.fill_slot_data()
        self.assertEqual({"example": {"name": "Example Plugin", "version": "1.0.0"},
                          "test_everything": {"name": "Test Everything", "version": "0.1.0"}}, data["plugins"])
        self.assertEqual(100, data["plugin_options"]["example"]["example_welcome_gold"])
        self.assertEqual(1, data["plugin_options"]["test_everything"]["test_plugin_mode"])
        self.assertEqual("Hello from the example plugin", data["plugin_data"]["example"]["greeting"])
        self.assertTrue(data["plugin_data"]["example"]["hooked"], "fill_slot_data hook ran")
        self.assertEqual(["generate_early", "before_create_items", "create_items"], data["test_plugin_steps"])


@_needs_plugins
class TestPluginsOff(WorldTestBase):
    game = "Monster Sanctuary"
    options = {"disabled_plugins": ["example", "test_everything"]}

    def test_nothing_from_plugins(self):
        names = {location.name for location in self.multiworld.get_locations(self.player)}
        self.assertNotIn(CHEST, names)
        self.assertNotIn("(Example) Mountain Path Welcome", names)
        self.assertIn(REMOVED, names)
        self.assertNotIn("Example Potion Bundle", [item.name for item in self.multiworld.itempool])
        self.assertNotIn("Sanctuary Token", [item.name for item in self.multiworld.precollected_items[self.player]])
        data = self.world.fill_slot_data()
        self.assertEqual({}, data["plugins"])
        self.assertNotIn("test_plugin_steps", data)
