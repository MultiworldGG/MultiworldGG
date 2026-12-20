from .bases import NineSolsTestBase

# Prison's (non-ER) entrance has a unique logic challenge.

# The "normal" entrance via the Jiequan 1 fight is not repeatable, so we can't
# let you use it until you can reach the Prison root node after taking it.
# This requires both apworld logic and client-side code to have "summary logic"
# listing exactly which items can get you to the Prison root node.

# These tests assert that the "summary logic" matches the real logic.

class TestPrisonNodeSummaryLogicWithWeakenedState(NineSolsTestBase):
    options = {
        "shuffle_grapple": True,
        "shuffle_wall_climb": True,
        "shuffle_ledge_grab": True,
        "prevent_weakened_prison_state": False,
    }

    def test_default(self):
        # Bypass the Jiequan 1 event so we can easily test just the Prison logic
        self.world.get_region("FSP - Root Node").add_exits(["Prison - Torture Room"])

        # Check the bypass is working as intended by asserting on the first location
        self.assertNotReachableWith("Prison: Examine Scroll in Lower Right Cell", [])  # because shuffle_ledge_grab
        self.assertReachableWith("Prison: Examine Scroll in Lower Right Cell", [
            "Mystic Nymph: Scout Mode"
        ])
        self.assertReachableWith("Prison: Examine Scroll in Lower Right Cell", [
            "Cloud Leap"
        ])

        # The important part
        self.assertRegionNotReachableWith("Prison - Root Node", [])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Grapple",
        ])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Cloud Leap",
        ])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Grapple",
            "Ledge Grab"
        ])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Grapple",
            "Mystic Nymph: Scout Mode"
        ])
        # for prevent_weakened_prison_state: false, the Jiequan 1 Event is satisfied by exactly 2 item combinations
        self.assertRegionReachableWith("Prison - Root Node", [
            "Grapple",
            "Cloud Leap",
        ])
        self.assertRegionReachableWith("Prison - Root Node", [
            "Grapple",
            "Ledge Grab",
            "Mystic Nymph: Scout Mode"
        ])


class TestPrisonNodeSummaryLogicWithoutWeakenedState(NineSolsTestBase):
    options = {
        "shuffle_grapple": True,
        "shuffle_wall_climb": True,
        "shuffle_ledge_grab": True,
        "prevent_weakened_prison_state": True,
    }

    def test_default(self):
        # Bypass the Jiequan 1 event so we can easily test just the Prison logic
        self.world.get_region("FSP - Root Node").add_exits(["Prison - Torture Room"])

        # the first location is free with prevent_weakened_prison_state
        self.assertReachableWith("Prison: Examine Scroll in Lower Right Cell", [])

        # Check the bypass is working as intended
        self.assertRegionNotReachableWith("Prison - Middle Right Cell", [])  # because shuffle_ledge_grab
        self.assertRegionReachableWith("Prison - Middle Right Cell", [
            "Grapple"
        ])
        self.assertRegionReachableWith("Prison - Middle Right Cell", [
            "Cloud Leap"
        ])

        # The important part
        self.assertRegionNotReachableWith("Prison - Root Node", [])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Grapple",
        ])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Grapple",
            "Ledge Grab"
        ])
        self.assertRegionNotReachableWith("Prison - Root Node", [
            "Grapple",
            "Mystic Nymph: Scout Mode"
        ])
        # for prevent_weakened_prison_state: false, the Jiequan 1 Event is satisfied by exactly 2 item combinations
        self.assertRegionReachableWith("Prison - Root Node", [
            "Cloud Leap",
        ])
        self.assertRegionReachableWith("Prison - Root Node", [
            "Grapple",
            "Ledge Grab",
            "Mystic Nymph: Scout Mode"
        ])
