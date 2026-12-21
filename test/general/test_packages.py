import unittest
import os


class TestPackages(unittest.TestCase):
    world_relevant = True

    def test_packages_have_init(self):
        """Test that all world folders containing .py files also have a __init__.py file,
        to indicate full package rather than namespace package."""
        import Utils
        from worlds import test_worlds_filter

        # Ignore directories with these names.
        ignore_dirs = {".github"}

        worlds_path = Utils.local_path("worlds")
        for dirpath, dirnames, filenames in os.walk(worlds_path):
            # Drop ignored directories from dirnames, excluding them from walking.
            dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
            if dirpath == worlds_path and test_worlds_filter is not None:
                # under AP_TEST_WORLDS, skip worlds outside the scope; _* folders are base modules, not worlds
                dirnames[:] = [d for d in dirnames if d.startswith("_") or d in test_worlds_filter]
            with self.subTest(directory=dirpath):
                self.assertEqual("__init__.py" in filenames, any(file.endswith(".py") for file in filenames))
