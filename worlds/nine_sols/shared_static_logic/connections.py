connections_data = [
    # Apeman Facility (Monitoring)
    { "from": "AF (Monitoring) - Root Node", "to": "AF (Monitoring) - Vents", "requires": [ { "anyOf": [
        { "item": "Wall Climb" },
        [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    ] } ] },
    { "from": "AF (Monitoring) - Vents", "to": "AF (Monitoring) - Exit", "requires": [] },
    # Exit -> Vents can theoretically be done with CL + ledge storage getup, but there's no ledge there
    { "from": "AF (Monitoring) - Exit", "to": "AF (Monitoring) - Root Node", "requires": [] },
    # since upper AFM is inaccessible otherwise, the mod will unlock AFM's root node when you walk into AFM

    { "from": "AF (Monitoring) - Exit", "to": "AF (Elevator) - Upper Root Node", "requires": [], "portal_name": "AFM_RIGHT_PORTAL" },
    { "from": "AF (Elevator) - Upper Root Node", "to": "AF (Monitoring) - Exit", "requires": [],
      "portal_name": "AFE_UPPER_LEFT_PORTAL", "bow_hovers": 1 },

    # Apeman Facility (Elevator)
    {
        "from": "AF (Elevator) - Upper Root Node", "to": "AF (Elevator) - Enter Tutorial Arena",
        "requires": [ { "anyOf": [
            { "item": "Grapple" },
            { "item": "Cloud Leap" },
            [
                { "item": "Air Dash" }, # CS-Dash is too short, and no enemy for T-dash
                { "item": "Ledge Grab" }
            ]
        ] } ],
        "medium_requires": [
            { "item": "Trick - Long Jump with Swift Runner" }, # SR-jump from the left stairs
            { "item": "Air Dash" }, # dash onto the roof above the root node
            { "item": "Trick - Bow Hover" } # then hover from this roof past the grapple target
        ] # parry hover is redundant with vanilla AD + LG, since you need (CL or (SR and AD)) to get onto the roof
    },
    { "from": "AF (Elevator) - Leave Tutorial Arena", "to": "AF (Elevator) - Upper Root Node", "requires": [] }, # from this side, single jump is enough
    {
        "from": "AF (Elevator) - Enter Tutorial Arena", "to": "AF (Elevator) - Leave Tutorial Arena",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, { "item": "Air Dash" }, { "item": "Cloud Leap" } # to reach the arena's upper enemy
        ] } ],
        "medium_requires": [] # T-dash
    },
    { "from": "AF (Elevator) - Leave Tutorial Arena", "to": "AF (Elevator) - Between Root Nodes", "requires": [] },
    # this assumes the elevator call button is enabled by the mod, since it's impassable otherwise
    { "from": "AF (Elevator) - Between Root Nodes", "to": "AF (Elevator) - Enter Tutorial Arena", "requires": [] },
    {
        "from": "AF (Elevator) - Between Root Nodes", "to": "AF (Elevator) - Upper Right Pagoda",
        "requires": [ { "anyOf": [
            { "item": "Grapple" },
            [ { "item": "Air Dash" }, { "item": "Ledge Grab" } ],
            { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Grapple" },
            { "item": "Ledge Grab" }, # AD is replaced by T-dash
            { "item": "Cloud Leap" }
        ] } ]
    },
    # moving boxes requires nothing to traverse (though the lower level of it is a trap without WC/LG/AD/CL),
    # which is why "Between Root Nodes" gets to remain a single region
    { "from": "AF (Elevator) - Between Root Nodes", "to": "AF (Elevator) - Lower Root Node", "requires": [] },
    # this assumes the elevator call button is enabled by the mod, since it's impassable otherwise
    {
        "from": "AF (Elevator) - Lower Root Node", "to": "AF (Elevator) - Between Root Nodes",
        "requires": [ { "item": "Grapple" } ],
        "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] # CL + LS vault
    },
    { "from": "AF (Elevator) - Lower Root Node", "to": "AF (Elevator) - Baichang Arena", "requires": [ { "anyOf": [
        { "item": "Wall Climb" },
        [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    ] } ] },
    { "from": "AF (Elevator) - Lower Root Node", "to": "AF (Elevator) - Statue Chest", "requires": [] }, # drop down
    { "from": "AF (Elevator) - Right Exit", "to": "AF (Elevator) - Baichang Arena", "requires": [] }, # one-way door
    { "from": "AF (Elevator) - Baichang Arena", "to": "AF (Elevator) - Lower Root Node", "requires": [
        { "item": "Cloud Leap" }
    ] },
    {
        "from": "AF (Elevator) - Baichang Arena", "to": "AF (Elevator) - Moving Boxes Below Root Node",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" },
            [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            [
                { "item": "Trick - Long Jump with Swift Runner" }, # replaces one of AD or CL
                { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } # but not both
            ]
        ] } ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # LS parry hover
            { "item": "Cloud Leap" } # CL is the only way to set up LS here
        ]
    },
    {
        "from": "AF (Elevator) - Moving Boxes Below Root Node", "to": "AF (Elevator) - Baichang Arena",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" },
            [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            { "item": "Cloud Leap" }, # and T-dash
            { "item": "Air Dash" } # and T-dash
        ] } ],
        "ls_requires": [
            { "item": "Ledge Grab" } # T-dash setup from 2nd box to chest platform, parry hover the rest
        ]
    },
    { "from": "AF (Elevator) - Moving Boxes Below Root Node", "to": "AF (Elevator) - Below Root Node", "requires": [] }, # just drop down
    {
        "from": "AF (Elevator) - Below Root Node", "to": "AF (Elevator) - Moving Boxes Below Root Node",
        "requires": [ { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] } ],
        "medium_requires": [ { "item": "Grapple" } ] # T-dash from the grapple platform (move camera to keep box spawned)
    },
    {
        "from": "AF (Elevator) - Below Root Node", "to": "AF (Elevator) - Statue Chest", # climb up from the ground as intended
        "requires": [ { "anyOf": [
            { "item": "Grapple" },
            { "item": "Cloud Leap" }
        ] } ]
    },
    {
        "from": "AF (Elevator) - Moving Boxes Below Root Node", "to": "AF (Elevator) - Statue Chest", # use the moving box as our starting point instead
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            { "item": "Air Dash" }, # and T-dash
            { "item": "Trick - Long Jump with Swift Runner" } # and T-dash
        ] } ],
        "ls_requires": [ { "item": "Ledge Grab" } ] # LS parry hover from the moving box, T-dash setup
    },
    {
        "from": "AF (Elevator) - Statue Chest", "to": "AF (Elevator) - Lower Root Node",
        "requires": [ { "item": "Grapple" } ],
        "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] # carry LS from the moving box
    },
    {
        "from": "AF (Elevator) - Below Root Node", "to": "AF (Elevator) - Lower Left Exit",
        "requires": [ { "anyOf": [
            [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ],
            [ { "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" } ],
            [
                { "item": "Grapple" },
                { "anyOf": [ { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
            ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" }, { "item": "Tai-Chi Kick" } ] } # and T-dash
        ] } ],
        "ls_requires": [ { "item": "Ledge Grab" } ] # T-Dash setup at moving boxes, then parry hover
    }, # with precise jumps, TCK alone is enough
    {
        "from": "AF (Elevator) - Lower Left Exit", "to": "AF (Elevator) - Below Root Node",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" },
            [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            [
                { "item": "Cloud Leap" },
                { "anyOf": [ { "item": "Air Dash" }, { "item": "Trick - Long Jump with Swift Runner" }, { "item": "Charged Strike"} ] }
            ],
            [ { "item": "Air Dash" }, { "item": "Charged Strike" } ]
        ] } ]
    }, # no access to LS from this side

    { "from": "AF (Elevator) - Baichang Arena", "to": "Central Hall - Center", "requires": [] }, # elevator

    # CTH's lower *left* exit
    { "from": "AF (Elevator) - Right Exit", "to": "CTH - Lower Exits", "requires": [],
      "portal_name": "AFE_RIGHT_PORTAL", "bow_hovers": 1 },
    { "from": "CTH - Lower Exits", "to": "AF (Elevator) - Right Exit", "requires": [], "portal_name": "CTH_LOWER_LEFT_PORTAL" },

    { "from": "AF (Elevator) - Lower Left Exit", "to": "AF (Depths) - Right Exit", "requires": [],
      "portal_name": "AFE_LOWER_LEFT_PORTAL", "bow_hovers": 1 },
    { "from": "AF (Depths) - Right Exit", "to": "AF (Elevator) - Lower Left Exit", "requires": [], "portal_name": "AFD_RIGHT_PORTAL" },

    # Apeman Facility (Depths)
    {
        "from": "AF (Depths) - Upper Left Exit", "to": "AF (Depths) - Crystal Caves",
        "requires": [ { "anyOf": [
            # first jump: grapple OR CL # need extra height so no AD
            # over crystals: CL OR AD
            # after dropping down past crystals, moving far enough left: grapple OR AD OR CL
            # and finally moving right to the chest platform: AD OR CL OR WC (single jump is enough)
            # the trick is that if you don't have WC, then you can't use just AD or just CL for both the left and right
            # movements, so the full drop is: (AD AND CL) OR (grapple AND (AD OR CL)) OR (WC AND (grapple OR AD OR CL))
            # so for the whole cave, these are the minimal combinations:
            [ { "item": "Grapple" }, { "item": "Air Dash" } ],
            [
                { "item": "Cloud Leap" },
                { "anyOf": [ { "item": "Grapple" }, { "item": "Wall Climb" }, { "item": "Air Dash" } ] }
            ]
        ] } ],
        "medium_requires": [
            { "item": "Charged Strike" }, # using CS-dashes over the highest spikes and during the drop
            { "anyOf": [ # the two times a grapple target is present
                { "item": "Grapple" }, # either use grapple as intended
                { "item": "Cloud Leap" } # or we need CL to skip them (AD won't work for the 1st target)
            ] }
        ] # bow hover wouldn't help, no qi source for t-dash
    },
    {
        "from": "AF (Depths) - Crystal Caves", "to": "AF (Depths) - Upper Left Exit",
        "requires": [
            { "item": "Wall Climb" },
            { "item": "Grapple" },
            # grapple seems hard required? unless you use T-dash AND CL, that's even longer than AD
            # AD OR CL is needed to go back over the crystals anyway
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
        ],
        "medium_requires": [
            { "item": "Wall Climb" },
            { "anyOf": [ { "item": "Grapple" }, { "item": "Cloud Leap" } ] } # and T-dash
        ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # CL setup right of the chest
            { "item": "Cloud Leap" }, # triple jump around the crystals, with the 3rd jump moving right so
            { "item": "Grapple" } # you can grapple the target as intended, then a 4th jump/another CL to the tiny rock ledge
        ]
    },
    { "from": "AF (Depths) - Crystal Caves", "to": "AF (Depths) - Shangui Arena", "requires": [ { "item": "Air Dash" } ] },
    { "from": "AF (Depths) - Crystal Caves", "to": "AF (Depths) - Root Node", "requires": [] },
    {
        "from": "AF (Depths) - Root Node", "to": "AF (Depths) - Shangui Arena",
        "requires": [{ "item": "Air Dash" }, { "item": "Cloud Leap" }],
        "medium_requires": [ { "anyOf": [
            { "item": "Air Dash" }, # and T-dash
            { "item": "Cloud Leap" }, # and T-dash (or SR or CS-dash)
            [ { "item": "Charged Strike" }, { "item": "Trick - Long Jump with Swift Runner" } ] # and T-dash
        ] } ]
    },
    {
        "from": "AF (Depths) - Root Node", "to": "AF (Depths) - Crystal Caves",
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }] # triple jump from node platform to caves platform
    }, # we thought this triple jump had to start in the Arena entrance, which required (AD or SR) too, but apparently not
    { "from": "AF (Depths) - Root Node", "to": "AF (Depths) - Small Chest Below Root Node", "requires": [] }, # one-way fall
    { "from": "AF (Depths) - Root Node", "to": "AF (Depths) - Lower Left Exit", "requires": [] }, # one-way fall
    {
        "from": "AF (Depths) - Lower Left Exit", "to": "AF (Depths) - Small Chest Below Root Node",
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # LS vault
        # though you have to run all the way to the right for a usable ledge
    },
    { "from": "AF (Depths) - Lower Left Exit", "to": "AF (Depths) - Right Exit", "requires": [] }, # one-way door
    {
        "from": "AF (Depths) - Right Exit", "to": "AF (Depths) - Lower Level",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # T-dash # bow hover also works, as does (LG AND (SR OR CS-dash))
    },
    { "from": "AF (Depths) - Lower Level", "to": "AF (Depths) - Right Exit", "requires": [ { "anyOf": [
        { "item": "Tai-Chi Kick" },
        [ { "item": "Air Dash" }, { "item": "Ledge Grab" } ],
        { "item": "Cloud Leap" }
    ] } ] },
    {
        "from": "AF (Depths) - Lower Level", "to": "AF (Depths) - Under Lower Left Exit",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" },
            [
                { "item": "Grapple" },
                { "anyOf": [ { "item": "Air Dash" }, { "item": "Tai-Chi Kick" } ] }
            ]
        ] } ],
        "medium_requires": [ # T-dash past the first TCK target
            { "item": "Trick - Long Jump with Swift Runner" }, # SR onto the rope, climb up to parry enemy
         # drop and T-dash again past the last TCK target
            { "item": "Grapple"}
        ],
        # bow hover could maybe help, but no guarantee you'll have an arrow
        "ls_requires": [ # do the AD setup on the ledge right of Lower Level chest
            { "item": "Ledge Grab" }, { "item": "Air Dash" } # then parry vault up to the rope instead of CL or G
        ]
    },
    {
        "from": "AF (Depths) - Under Lower Left Exit", "to": "AF (Depths) - Lower Level",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # T-dash
    },
    { "from": "AF (Depths) - Under Lower Left Exit", "to": "AF (Depths) - Lower Left Exit", "requires": [
        { "item": "Mystic Nymph: Scout Mode" },
        { "anyOf": [ { "item": "Grapple" }, { "item": "Cloud Leap" } ] }
    ] },
    # you may need to nymph hack the door from below, then fall through that door from above to reach the ULLE chest
    { "from": "AF (Depths) - Lower Left Exit", "to": "AF (Depths) - Under Lower Left Exit", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }, # nymph hack the door from below
        { "region": "AF (Depths) - Lower Level" } # this chest platform is plenty close to the hack point
        # backtrack to Lower Left Exit, fall down, hold left, grab the rope, jump to ULLE platform; all itemless
    ] },
    {
        "from": "AF (Depths) - Lower Left Exit", "to": "AF (Depths) - Climb to Root Node",
        "requires": [ { "anyOf": [{ "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" }] } ],
        "ls_requires": [ # T-dash setup using a ledge on the Right Exit->Lower Level path
            { "item": "Ledge Grab" } # then LS vault up to LG onto the first platform of the climb
        ] # then parry the flying enemy so you can jump, T-dash and LG onto the second platform
    },
    { "from": "AF (Depths) - Climb to Root Node", "to": "AF (Depths) - Root Node", "requires": [] }, # one-way door
    { "from": "AF (Depths) - Climb to Root Node", "to": "AF (Depths) - Upper Right", "requires": [] }, # hack the lift OR CL broken platforms near node
    { "from": "AF (Depths) - Upper Right", "to": "AF (Depths) - Upper Right Chest", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }, # to hold the right box in place
        { "anyOf": [ { "item": "Wall Climb" }, { "item": "Cloud Leap" } ] } # to get on top of the left box
    ] },

    { "from": "AF (Depths) - Upper Left Exit", "to": "Factory (U) - Lower Right Exit", "requires": [], "portal_name": "AFD_UPPER_LEFT_CRATES" },
    { "from": "Factory (U) - Lower Right Exit", "to": "AF (Depths) - Upper Left Exit", "requires": [],
      "portal_name": "FU_LOWER_RIGHT_CRATES", "bow_hovers": 1 },

    { "from": "AF (Depths) - Lower Left Exit", "to": "PR (West) - Root Node", "requires": [], "portal_name": "AFD_LOWER_LEFT_TRANSPORTER" },
    { "from": "PR (West) - Root Node", "to": "AF (Depths) - Lower Left Exit", "requires": [], "portal_name": "PRW_LEFT_TRANSPORTER" },

    # Central Hall
    { "from": "Central Hall - Center", "to": "Central Hall - Left", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }
    ] },
    { "from": "Central Hall - Center", "to": "Central Hall - Upper Right Exit", "requires": [
        { "item": "Tai-Chi Kick" }
    ] }, # kick AND hacking
    { "from": "Central Hall - Center", "to": "Central Hall - Lower Right Exit", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }
    ] },
    { "from": "Central Hall - Center", "to": "Central Hall - Right Vents", "requires": [ { "anyOf": [
        [ { "item": "Tai-Chi Kick" }, { "item": "Ledge Grab" } ],
        { "item": "Cloud Leap" }
    ] } ] }, # the 1st jump can be an LS getup, but not the 2nd
    {
        "from": "Central Hall - Right Vents", "to": "Central Hall - Left Vents",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" }, { "item": "Air Dash" }
        ] } ],
        "medium_requires": [] # T-dash
    },
    { "from": "Central Hall - Left Vents", "to": "Central Hall - Left", "requires": [] }, # one-way fall + shortcut rope

    { "from": "Central Hall - Left", "to": "Central Hall - Center",
    "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] # three triple jumps get you through the vents backwards
    },
    { "from": "Central Hall - Center", "to": "FSP - Root Node", "requires": [] }, # rando will make this a one-way door

    { "from": "Central Hall - Right Vents", "to": "CTH - Above Elevator", "requires": [],
      "portal_name": "CH_BOTTOM_VENT_SHAFT", "one_way_target_name": "CTH_UPPER_LEFT_VENT_SHAFT" }, # one-way fall

    { "from": "Central Hall - Upper Right Exit", "to": "LYR - Left Exit", "requires": [], "portal_name": "CH_UPPER_RIGHT_PORTAL" },
    { "from": "LYR - Left Exit", "to": "Central Hall - Upper Right Exit", "requires": [],
      "portal_name": "LYR_LEFT_PORTAL", "bow_hovers": 1 },

    { "from": "Central Hall - Lower Right Exit", "to": "CTH - Entering Through Upper Left Portal", "requires": [], "portal_name": "CH_LOWER_RIGHT_PORTAL" },
    { "from": "CTH - Entering Through Upper Left Portal", "to": "CTH - Upper Left Exit", "requires": [] },
    {
        "from": "CTH - Upper Left Exit", "to": "Central Hall - Lower Right Exit",
        "requires": [],
        "portal_name": "CTH_UPPER_LEFT_PORTAL",
        "arrival_region": "CTH - Entering Through Upper Left Portal"
    },

    { "from": "Central Hall - Left", "to": "Cortex Center - Right Exit", "requires": [], "portal_name": "CH_UPPER_LEFT_PORTAL" },
    { "from": "Cortex Center - Right Exit", "to": "Central Hall - Left", "requires": [], "portal_name": "CC_RIGHT_PORTAL" },

    # Four Seasons Pavilion
    {
        "from": "FSP - Root Node", "to": "FSP - Roof",
        "requires": [
            { "item": "(Artifact) Unknown Seed" }, # plant the tree
            { "item": "(Artifact) GM Fertilizer", "count": 2 }, # fully grow the tree
            { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] } # jump from tree platform to roof
        ],
        # CL setup wherever, then CL + LS vault + CL again onto the Half-Grown Tree Chest ledge,
        # use that ledge for another CL setup, then one more CL + LS vault + CL combo
        "ls_requires": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    },

    # Cortex Center
    {
        "from": "Cortex Center - Right Exit", "to": "Cortex Center - Root Node",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [ { "item": "Trick - Break CS Barrier With Bow" } ]
    },
    { "from": "Cortex Center - Root Node", "to": "Cortex Center - Root Node After Boss", "requires": [
        { "item": "Event - Lady Ethereal Soulscape Unlocked" },
        {
            "option": "skip_soulscape_platforming",
            "true": [],
            "false": [
                { "item": "Tai-Chi Kick" }, # hard-required after the 4th hot spring to reveal an otherwise invincible and mandatory enemy
                { "item": "Wall Climb" }, # hard-required multiple times after the 6th hot spring where you follow the nymph,
                    # either clinging to a wall waiting for the nymph, or climbing a wall before the nymph adds spikes to it.
                { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] } # the very last nymph-following section
                    # has 2 innocuous jumps that require the extra verticality of LG OR CL
            ] # If we were writing logic for just the soulscape, there'd also be an AD in here
        },
        { "item": "Air Dash" } # Lady Ethereal herself requires Air Dash to evade the phase 3 orb, making CL fully redundant
    ] },
    { "from": "Cortex Center - Root Node", "to": "Cortex Center - After Large Door", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }
    ] }, # one-way nymph hack door
    {
        "from": "Cortex Center - After Large Door", "to": "Cortex Center - Caves Upper Right",
        "requires": [
            { "item": "Grapple" },
            { "item": "Wall Climb" },
            { "anyOf": [ { "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" } ] }
        ],
        "ls_requires": [ { "anyOf": [
            [
                { "item": "Grapple" },
                { "item": "Wall Climb" }, # the narrow vertical shaft is the same as before
                { "item": "Ledge Grab" } # get qi from the flyer in the middle, T-dash setup on the ledge below it,
                # climb normally until the final rope, and finally use LS parry vault instead of TCK or CL
            ],
            [
                { "item": "Cloud Leap" },
                { "item": "Ledge Grab" }, # triple jump from the rope to the WC surface, skipping grapple
                { "item": "Wall Climb" }
            ]
        ] } ]
    },
    {
        "from": "Cortex Center - Caves Upper Right", "to": "Cortex Center - Caves Upper Left",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    {
        "from": "Cortex Center - Caves Upper Left", "to": "Cortex Center - Caves Upper Right",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    { "from": "Cortex Center - Caves Upper Left", "to": "Cortex Center - Caves Middle Left", "requires": [] },
    { "from": "Cortex Center - Caves Middle Left", "to": "Cortex Center - Caves Upper Left", "requires": [ { "anyOf": [
        { "item": "Wall Climb" },
        [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    ] } ] },
    { "from": "Cortex Center - Caves Middle Left", "to": "Cortex Center - Caves Lower Left", "requires": [ { "anyOf": [
        { "item": "Grapple" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
    ] } ] },
    {
        "from": "Cortex Center - Caves Lower Left", "to": "Cortex Center - Caves Middle Left",
        "requires": [
            { "item": "Wall Climb" },
            { "anyOf": [
                [ # use the TCK targets for the upper half of the room as intended
                    { "item": "Tai-Chi Kick" },
                    { "anyOf": [ # then we need either CL or LG for the high ledges in the lower half
                        { "item": "Cloud Leap" },
                        [
                            { "item": "Ledge Grab" }, # and if we're using LG for the high ledges,
                            { "anyOf": [ # the long horizontal jump over crystals becomes a problem
                                { "item": "Grapple" },
                                { "item": "Air Dash" }
                            ] }
                        ]
                    ] }
                ],
                [ # or bring enough horizontal movement you can ignore the TCK targets
                    { "item": "Cloud Leap" },
                    { "item": "Air Dash" }
                ]
            ] }
        ],
        "medium_requires": [
            { "item": "Wall Climb" },
            { "anyOf": [
                [ # use the TCK targets for the upper half of the room as intended
                    { "item": "Tai-Chi Kick" },
                    { "anyOf": [ # then we need either CL or LG for the high ledges in the lower half
                        { "item": "Cloud Leap" },
                        { "item": "Ledge Grab" } # and T-dash replaces the (G OR AD) part
                    ] }
                ],
                { "item": "Cloud Leap" }, # CL + WC + T-dash is a complete solution
                [
                    { "item": "Air Dash" }, # if we're using AD + T-dash for the upper half of the room,
                    { "item": "Ledge Grab" } # then we still need LG for the high ledges in the lower half
                ]
            ] }
        ],
        "ls_requires": [ # to skip WC completely...
            { "item": "Cloud Leap" },
            { "item": "Ledge Grab" }, # you can triple jump
            { "item": "Tai-Chi Kick" } # into the TCK targets
        ]
    },
    { "from": "Cortex Center - Caves Lower Left", "to": "Cortex Center - After Large Door", "requires": [] }, # one-way fall + shortcut rope
    {
        "from": "Cortex Center - After Large Door", "to": "Cortex Center - Caves Lower Left",
        "requires": [
            { "item": "Air Dash" }, { "item": "Cloud Leap" }, { "item": "Grapple" }
        ],
        "medium_requires": [
            { "item": "Air Dash" },
            { "item": "Cloud Leap" },
            { "anyOf": [
                { "item": "Grapple" },
                { "item": "Charged Strike" } # CS-dash (or bow knockback, but I took that out of logic)
            ] }
        ],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # triple jump
    }, # any% NMG speedrun uses T-dash (and bow and CS and grapple) here, but there's no enemy for rando to get qi
    { "from": "Cortex Center - Caves Lower Left", "to": "Cortex Center - Left Exit", "requires": [] },
    { "from": "Cortex Center - Left Exit", "to": "Cortex Center - Caves Lower Left", "requires": [ { "item": "Grapple" } ] },

    { "from": "Cortex Center - Left Exit", "to": "Factory (GH) - Right Exit", "requires": [], "portal_name": "CC_LEFT_PORTAL" },
    { "from": "Factory (GH) - Right Exit", "to": "Cortex Center - Left Exit", "requires": [], "portal_name": "FGH_RIGHT_PORTAL" },

    # Central Transport Hub
    { "from": "CTH - Upper Left Exit", "to": "CTH - Bottom of Large Shaft", "requires": [] }, # elevator combat gauntlet
    { # we have to use the special arrival_region here to rule out arriving in CTH some other way then taking the elevator up
        "from": "CTH - Entering Through Upper Left Portal", "to": "CTH - Elevator Shaft Alcove",
        "requires": [] # during the initial elevator combat gauntlet, or come back later and simply fall down the shaft
    },
    { "from": "CTH - Bottom of Large Shaft", "to": "CTH - Upper Left Exit", "requires": [] }, # take elevator up
    {
        "from": "CTH - Bottom of Large Shaft", "to": "CTH - Elevator Shaft Alcove",
        "requires": [ # if you must climb up to it
            { "item": "Wall Climb" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ],
        "medium_requires": [
            { "item": "Wall Climb" }, # for the vertical part
            { "anyOf": [ # for crossing the shaft horizontally
                { "item": "Air Dash" }, # and T-dash
                { "item": "Cloud Leap" }, # and T-dash
                [ { "item": "Charged Strike" }, { "item": "Trick - Long Jump with Swift Runner" } ], # *and* T-dash
                { "item": "Trick - Bow Hover" }
            ] }
        ],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # wall slide and parry hover replace WC and AD
    },
    {
        "from": "CTH - Bottom of Large Shaft", "to": "CTH - Yanren Arena",
        "requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # to make the crate move
            { "anyOf": [ { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }, # to reach the crate
            { "item": "Wall Climb" } # to ride the crate, and climb to arena afterward
        ],
        "medium_requires": [ { "anyOf": [
            [
                { "item": "Mystic Nymph: Scout Mode" }, # to make the crate move
                # T-dash (or CS-dash) to reach the crate without TCK
                { "item": "Wall Climb" } # to ride the crate, and climb to arena afterward
            ],
            [ # skip nymph / activating the crate by platforming all the way through the tunnel with:
                { "item": "Cloud Leap" }, # and T-dash
                { "anyOf": [
                    [ # use the TCK target so we can save CL for getting on top of the box
                        { "item": "Tai-Chi Kick" },
                        { "item": "Air Dash" }
                    ],
                    [ # or use the TCK target so we can save CL, but...
                        { "item": "Tai-Chi Kick" },
                        { "item": "Charged Strike" }, # a shorter CS-dash instead of AD
                        { "item": "Ledge Grab" } # so CL is just barely enough to grab the crate's corner
                    ],
                    [ # or use CL to skip the TCK target and WC up the side of the box
                        { "item": "Air Dash" },
                        { "item": "Wall Climb" }
                    ]
                ] }
            ],
            [ # skip nymph and cloud leap and land on the crate side at the end with:
                {"item": "Wall Climb"}, {"item":"Air Dash"}, {"item": "Tai-Chi Kick"}, # and T-dash
                {"anyOf": [
                    [ # use swift runner to preserve momentum on the TCK target
                        {"item":"Trick - Long Jump with Swift Runner"}

                    ],
                    [ # or use charged strike to gain the extra distance and reach the crate side
                        {"item": "Charged Strike"}
                    ]

                ] }


            ]
        ] } ],
        "ls_requires": [ # instead of TCK, we use CL and slash vault inside the tunnel to get a 2nd AD and CL
            { "item": "Ledge Grab" }, { "item": "Air Dash" }, { "item": "Cloud Leap" } # and T-dash
        ]
    },
    { "from": "CTH - Yanren Arena", "to": "CTH - Middle Left Exit & Elevator", "requires": [] }, # one-way door
    { "from": "CTH - Above Elevator", "to": "CTH - Middle Left Exit & Elevator", "requires": [
        { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] }
    ] }, # not quite a one-way fall, but no locations and small ledges on the way
    { "from": "CTH - Upper Right Exit", "to": "CTH - Bottom of Large Shaft", "requires": [] }, # one-way door
    { "from": "CTH - Bottom of Large Shaft", "to": "CTH - Stairs Near Large Shaft", "requires": [] }, # hacking
    {
        "from": "CTH - Stairs Near Large Shaft", "to": "CTH - Lower Left Vents",
        "requires": [
            { "anyOf": [ { "item": "Wall Climb" }, { "item": "Air Dash" } ] }
        ],
        "medium_requires": [] # just T-dash
    },
    { "from": "CTH - Lower Left Vents", "to": "CTH - Stairs Near Large Shaft", "requires": [ { "item": "Wall Climb" } ] },
    { "from": "CTH - Lower Left Vents", "to": "CTH - Under Root Node", "requires": [] }, # single jump is enough
    {
        "from": "CTH - Under Root Node", "to": "CTH - Root Node",
        "requires": [ { "item": "Wall Climb" } ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # wall slide up the green wall
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] } # for LS setup
        ]
    },
    { "from": "CTH - Root Node", "to": "CTH - Under Root Node", "requires": [] }, # fall
    { "from": "CTH - Under Root Node", "to": "CTH - Lower Left Vents", "requires": [
        { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] }
    ] },
    { "from": "CTH - Root Node", "to": "CTH - Stairs Near Large Shaft", "requires": [] }, # one-way door
    {
        "from": "CTH - Under Root Node", "to": "CTH - Lower Right Vents",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" },
            [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
        ] } ],
        # while there's no qi source in this region, if you can get here then you must have passed through
        # either Lower Left Vents or Root Node, and both of those regions have enemies to parry
        "medium_requires": [ { "anyOf": [
            [ { "item": "Ledge Grab" }, { "item": "Trick - Long Jump with Swift Runner" } ], # and T-dash
            { "item": "Air Dash" } # AD *and* T-dash works without LG or SR; T-dash likes to "snap up" onto ledges
        ] } ]
        # no LS logic: bow hover into LS vault with AD setup works, but is redundant with medium logic
    },
    {
        "from": "CTH - Lower Right Vents", "to": "CTH - Below Vents Statue",
        "requires": [{ "item": "Tai-Chi Kick" }], # 2 TCK targets are stacked vertically
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }] # CL + LS vault
    },
    {
        "from": "CTH - Below Vents Statue", "to": "CTH - Vents Statue",
        "requires": [ { "anyOf": [ # TCK target over hazard and WC wall
            [
                { "item": "Wall Climb" }, # the intended way
                { "anyOf": [{ "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" }, { "item": "Air Dash" }] }
            ],
            [{ "item": "Cloud Leap" }, { "item": "Air Dash" }], # jump, dash, air jump can bypass grabbing the ledge
            [{ "item": "Cloud Leap" }, { "item": "Tai-Chi Kick" }, { "item": "Ledge Grab" }] # TCK then CL requires the ledge
        ] } ],
        "medium_requires": [{ "item": "Cloud Leap" }] # jump, T-dash, air jump
        # CL setup into bow hover into parry vault works, but is redundant with medium
    },
    { "from": "CTH - Lower Right Vents", "to": "CTH - Lower Exits", "requires": [] }, # one-way fall
    { "from": "CTH - Lower Exits", "to": "CTH - Lower Right Vents", "requires": [ { "anyOf": [
        { "item": "Grapple" }, { "item": "Cloud Leap" }
    ] } ] },

    { "from": "CTH - Middle Left Exit & Elevator", "to": "Central Hall - Center", "requires": [] }, # elevator

    { "from": "CTH - Middle Left Exit & Elevator", "to": "Galactic Dock - Root Node & Right Exit", "requires": [], "portal_name": "CTH_MIDDLE_LEFT_PORTAL" },
    { "from": "Galactic Dock - Root Node & Right Exit", "to": "CTH - Middle Left Exit & Elevator", "requires": [], "portal_name": "GD_RIGHT_PORTAL" },

    { "from": "CTH - Upper Right Exit", "to": "TRC - Ground Floor & Exits", "requires": [], "portal_name": "CTH_RIGHT_CRATES" },
    { "from": "TRC - Ground Floor & Exits", "to": "CTH - Upper Right Exit", "requires": [], "portal_name": "TRC_LEFT_CRATES" },

    # CTH's lower *right* exit
    { "from": "CTH - Lower Exits", "to": "PR (East) - Right Transporter", "requires": [], "portal_name": "CTH_LOWER_RIGHT_TRANSPORTER" },
    { "from": "PR (East) - Right Transporter", "to": "CTH - Lower Exits", "requires": [], "portal_name": "PRE_RIGHT_TRANSPORTER" },

    # Power Reservoir (East)
    { "from": "PR (East) - Right Transporter", "to": "PR (East) - Root Node", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # for laser barrier
    ] },
    { "from": "PR (East) - Root Node", "to": "PR (East) - Right Transporter", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # for laser barrier
    ] },
    {
        "from": "PR (East) - Root Node", "to": "PR (East) - Upper Right",
        "requires": [ { "anyOf": [ { "item": "Grapple" }, { "item": "Cloud Leap" } ] } ],
        "ls_requires": [{ "item": "Ledge Grab" }] # wall slide, any setup
    },
    { "from": "PR (East) - Upper Right", "to": "PR (East) - Root Node", "requires": [] },
    { "from": "PR (East) - Upper Right", "to": "PR (East) - Upper Left", "requires": [ { "anyOf": [
        { "item": "Grapple" }, { "item": "Cloud Leap" } # one-way hacking door, then this jump
    ] } ] },
    { "from": "PR (East) - Upper Left", "to": "PR (East) - Left Transporter", "requires": [] }, # one-way hacking elevator
    { "from": "PR (East) - Left Transporter", "to": "PR (East) - Root Node", "requires": [] }, # one-way door
    { "from": "PR (East) - Left Transporter", "to": "PR (East) - Jiaoduan Arena", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # for laser barrier
    ] },
    { "from": "PR (East) - Jiaoduan Arena", "to": "PR (East) - Root Node", "requires": [] }, # one-way debris

    { "from": "PR (East) - Left Transporter", "to": "PR (Central) - Right Transporter", "requires": [], "portal_name": "PRE_LEFT_TRANSPORTER" },
    { "from": "PR (Central) - Right Transporter", "to": "PR (East) - Left Transporter", "requires": [],
      "portal_name": "PRC_RIGHT_TRANSPORTER", "bow_hovers": 1 },

    # Power Reservoir (Central)
    {
        "from": "PR (Central) - Right Transporter", "to": "PR (Central) - Upper Right",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Long Jump with Swift Runner" },
            { "item": "Trick - Bow Hover" }
        ] } ]
    }, # (CS + AD + T-dash) works but is redundant # no ledge for parry hover
    {
        "from": "PR (Central) - Upper Right", "to": "PR (Central) - Upper Right Roof Statue",
        "requires": [ { "anyOf": [
            { "item": "Mystic Nymph: Scout Mode" }, # lower rope
            { "item": "Cloud Leap" } # or skip the rope entirely
        ] } ]
    },
    {
        "from": "PR (Central) - Upper Right", "to": "PR (Central) - Building Right of Light Bridge",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # T-dash
    },
    {
        "from": "PR (Central) - Building Right of Light Bridge", "to": "PR (Central) - Upper Right Roof Statue",
        "medium_requires": [ { "item": "Trick - Bow Hover" } ] # from the upper level
        # LS parry hover would work if we had a non-CL setup here; CL is redundant with the vanilla connection to URRS
    },
    { "from": "PR (Central) - Building Right of Light Bridge", "to": "PR (Central) - Light Bridge", "requires": [] }, # one-way door
    { "from": "PR (Central) - Light Bridge", "to": "PR (Central) - Backup Control Room", "requires": [] }, # one-way fall
    { "from": "PR (Central) - Backup Control Room", "to": "PR (Central) - Light Bridge", "requires": [] }, # hacking to unlock door right of Backup Control Room
    { "from": "PR (Central) - Left Transporter", "to": "PR (Central) - Chest Near Left Transporter",
     "requires": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
        ],
        "medium_requires": [ { "anyOf": [ #jump from edge of left transport platform with air dash, t-dash, and charged strike
             [ { "item": "Air Dash" }, { "item": "Charged Strike" }, { "item": "Ledge Grab" } ],
             [ { "item": "Cloud Leap" }, { "item": "Trick - Bow Hover" } ] #or hover from left transport platform and jump onto chest platform
            ] } ]
    },
    { "from": "PR (Central) - Chest Near Left Transporter", "to": "PR (Central) - Left Transporter", "requires": [] }, # fall
    { "from": "PR (Central) - Left Transporter", "to": "PR (Central) - Root Node", "requires": [] }, # one-way door
    { "from": "PR (Central) - Backup Control Room", "to": "PR (Central) - Root Node", "requires": [] }, # one-way door
    {
        "from": "PR (Central) - Left Transporter", "to": "PR (Central) - Above Root Node",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, { "item": "Cloud Leap" } # one-way hacking door, then this jump
        ] } ],
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }] # CL + LS vault from moving box
    },
    { "from": "PR (Central) - Above Root Node", "to": "PR (Central) - Chest Near Left Transporter", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # to open door
    ] },
    {
        "from": "PR (Central) - Above Root Node", "to": "PR (Central) - Chest Left of Light Bridge",
        "requires": [ { "anyOf": [
            [ { "item": "Tai-Chi Kick" }, { "item": "Wall Climb" } ],
            [
                { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] },
                { "anyOf": [ { "item": "Wall Climb" }, { "item": "Ledge Grab" } ] }
            ]
        ] } ],
        "medium_requires": [ # T-dashing across is not quite enough, still need:
            { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] }
        ]
    }, # parry hover would work, but the only ledge close enough needs CL
    { "from": "PR (Central) - Chest Left of Light Bridge", "to": "PR (Central) - Light Bridge", "requires": [] }, # one-way door

    { "from": "PR (Central) - Left Transporter", "to": "PR (West) - Right Transporter", "requires": [], "portal_name": "PRC_LEFT_TRANSPORTER" },
    { "from": "PR (West) - Right Transporter", "to": "PR (Central) - Left Transporter", "requires": [], "portal_name": "PRW_RIGHT_TRANSPORTER" },

    { "from": "PR (Central) - Light Bridge", "to": "Radiant Pagoda - Root Node", "requires": [
        { "region": "PR (Central) - Backup Control Room" } # AND hacking to restore power
    ], "portal_name": "PRC_BOSS_PORTAL" },

    # walking out of RP just works, even without the light bridge
    { "from": "Radiant Pagoda - Root Node", "to": "PR (Central) - Light Bridge", "requires": [], "portal_name": "RP_PORTAL" },

    # Power Reservoir (West)
    {
        "from": "PR (West) - Root Node", "to": "PR (West) - Guarded Chest",
        "requires": [ { "anyOf": [
            # without WC, using a TCK target is the only way to go between the two long platforms in the big room
            [ { "item": "Cloud Leap" }, { "item": "Tai-Chi Kick" } ],
            [
                { "item": "Wall Climb" },
                { "anyOf": [ # with WC and without TCK, the hard jump is from the right green wall to the upper long platform
                    [
                        { "item": "Cloud Leap" }, # is its own horizontal aid, so only 1 more horizontal boost needed
                        { "item": "Air Dash" } # is the only other horizontal movement we have (TCK would be redundant)
                    ],
                    [
                        { "item": "Grapple" }, # doesn't help in the big room, so 2 horizontal boosts needed
                        { "item": "Tai-Chi Kick" } # which on vanilla logic can only mean both TCK targets
                    ]
                ] }
            ]
        ] } ],
        "medium_requires": [ # the new logic here is using CS-dash and T-dash as possible "horizontal boosts"
            { "item": "Wall Climb" },
            { "anyOf": [
                { "item": "Cloud Leap" }, # and T-dash
                [
                    { "item": "Grapple" },
                    { "anyOf": [ { "item": "Air Dash" }, { "item": "Charged Strike" } ] } # and T-dash
                ]
            ] }
        ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # wall slide up the big room
            { "anyOf": [ # still need CL or G for the grapple points, and CL or T-dash for the final rope->platform jump
                { "item": "Cloud Leap" },
                { "item": "Grapple" }
            ] }
        ]
    },
    { "from": "PR (West) - Guarded Chest", "to": "PR (West) - Root Node", "requires": [ { "item": "Grapple" } ] },
    { "from": "PR (West) - Guarded Chest", "to": "PR (West) - Power Lines", "requires": [] }, # one-way debris+fall
    {
        "from": "PR (West) - Power Lines", "to": "PR (West) - Guarded Chest",
        "medium_requires": [
            { "item": "Trick - Break One-Way Barrier With Bow" },
            { "anyOf": [ { "item": "Grapple" }, { "item": "Cloud Leap" } ] },
            { "anyOf": [ { "item": "Wall Climb" }, { "item": "Ledge Grab" } ] }
        ]
    }, # LS is irrelevant here because the one-way barriers are too high to spider leap onto
    { "from": "PR (West) - Power Lines", "to": "PR (West) - Root Node", "requires": [] }, # one-way door
    { "from": "PR (West) - Power Lines", "to": "PR (West) - Tao Fruit", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # to open door, AND hacking 2
    ] },
    {
        "from": "PR (West) - Power Lines", "to": "PR (West) - Above Power Lines",
        "requires": [ { "anyOf": [
            { "item": "Wall Climb" }, # the intended way using the two boxes in the upper left and hacking a bridge
            [ { "item": "Cloud Leap" }, { "item": "Wall Climb" } ] # shortcut using the turret-blocking box in upper right
        ] } ],
        "ls_requires": [{ "item": "Ledge Grab" }] # wall slide in upper left room
    },
    { "from": "PR (West) - Above Power Lines", "to": "PR (West) - Right Transporter", "requires": [] }, # one-way door

    # Radiant Pagoda
    { "from": "Radiant Pagoda - Root Node", "to": "Radiant Pagoda - After Yingzhao", "requires": [] }, # TODO: combat logic?
    { "from": "Radiant Pagoda - After Yingzhao", "to": "Central Hall - Center", "requires": [] }, # elevator

    # Lake Yaochi Ruins
    {
        "from": "LYR - Left Exit", "to": "LYR - Root Node",
        "requires": [ { "anyOf": [
            { "item": "Grapple" },
            { "item": "Air Dash" },
            { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            { "item": "Charged Strike" },
            { "item": "Trick - Long Jump with Swift Runner" }
        ] } ]
    }, # LS can't help
    {
        "from": "LYR - Root Node", "to": "LYR - Left Exit",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # just T-dash
    },
    {
        "from": "LYR - Root Node", "to": "LYR - Upper Exit",
        "requires": [ { "item": "Cloud Leap" } ],
        "ls_requires": [{ "item": "Ledge Grab" }] # LS vault, any setup
    }, # any% runs do this
    { "from": "LYR - Upper Exit", "to": "LYR - Root Node", "requires": [] }, # fall
    {
        "from": "LYR - Root Node", "to": "LYR - Right Exit",
        "requires": [ { "anyOf": [
            { "item": "Air Dash" }, { "item": "Cloud Leap" }, # to jump over the two-ninja pit after the roof breaks
            { "item": "Mystic Nymph: Scout Mode" } # or hack the rope to climb out
        ] } ],
        "medium_requires": [] # just T-dash
        # then a one-way dragon boat ride, which requires no items
        # bow/parry hover works here (but is redundant) as long as you start it above the flying enemies
    },
    { # in the other direction, bow/parry hover are the only options
        "from": "LYR - Right Exit", "to": "LYR - Root Node",
        "medium_requires": [{ "item": "Trick - Bow Hover" }],
        "ls_requires": [{ "item": "Ledge Grab" }] # parry hover after T-dash setup
    },
    { "from": "LYR - Root Node", "to": "TRC - Upper Exit", "requires": [ { "item": "Elevator Access Token" } ] },

    { "from": "LYR - Root Node", "to": "Yinglong Canal - Upper Exit", "requires": [], "portal_name": "LYR_BOTTOM_PORTAL" },
    { "from": "Yinglong Canal - Upper Exit", "to": "LYR - Root Node", "requires": [], "portal_name": "YC_TOP_PORTAL" },

    { "from": "LYR - Right Exit", "to": "GoS (Entry) - Root Node", "requires": [],
      "portal_name": "LYR_RIGHT_PORTAL", "bow_hovers": 1 },
    { "from": "GoS (Entry) - Root Node", "to": "LYR - Right Exit", "requires": [],
      "portal_name": "GOSY_LEFT_PORTAL", "bow_hovers": 1 },

    { "from": "LYR - Upper Exit", "to": "Sky Tower - Lower Exit", "requires": [], "portal_name": "LYR_TOP_ELEVATOR" },
    { "from": "Sky Tower - Lower Exit", "to": "LYR - Upper Exit", "requires": [], "portal_name": "ST_BOTTOM_ELEVATOR" },

    # Greenhouse
    {
        "from": "Greenhouse - Root Node", "to": "Greenhouse - Chiyou & 1st Waterfall Hack",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    {
        "from": "Greenhouse - Chiyou & 1st Waterfall Hack", "to": "Greenhouse - Root Node",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    { "from": "Greenhouse - Chiyou & 1st Waterfall Hack", "to": "Greenhouse - 2nd Waterfall Hack", "requires": [] }, # hacking
    { "from": "Greenhouse - 2nd Waterfall Hack", "to": "Greenhouse - 3rd Waterfall Hack", "requires": [] }, # hacking
    { "from": "Greenhouse - 3rd Waterfall Hack", "to": "Greenhouse - Mutated Crops", "requires": [] }, # hacking
    { "from": "Greenhouse - Mutated Crops", "to": "Greenhouse - Shuigui Arena", "requires": [] }, # one-way fall
    { "from": "Greenhouse - Shuigui Arena", "to": "Greenhouse - Chiyou & 1st Waterfall Hack", "requires": [ { "item": "Mystic Nymph: Scout Mode" } ] },

    # one-way fall
    { "from": "Greenhouse - 2nd Waterfall Hack", "to": "W&OS - Center", "requires": [],
      "portal_name": "GREENHOUSE_BOTTOM_PORTAL", "one_way_target_name": "WOS_TOP_PORTAL", "target_bow_hovers": 1 },

    # Water & Oxygen Synthesis
    {
        "from": "W&OS - Center", "to": "W&OS - Left Exit",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # just T-dash
    }, # LS is redundant
    {
        "from": "W&OS - Left Exit", "to": "W&OS - Center",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [ { "item": "Trick - Bow Hover" } ]
    },
    {
        "from": "W&OS - Center", "to": "W&OS - Pipeline Panel",
        "requires": [ { "item": "Cloud Leap" } ],
        "medium_requires": [{ "item": "Trick - Bow Hover" }], # long leftward bow hover just under the stalactite
        "ls_requires": [{ "item": "Ledge Grab" }] # T-dash setup on ledge below shortcut rope
    },
    { "from": "W&OS - Left Exit", "to": "W&OS - Red Crystal Cave", "requires": [
        { "item": "Grapple" },
        { "anyOf": [ { "item": "Wall Climb" }, { "item": "Cloud Leap" } ] }
    ] },
    {
        "from": "W&OS - Red Crystal Cave", "to": "W&OS - Pipeline Panel",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    {
        "from": "W&OS - Pipeline Panel", "to": "W&OS - Red Crystal Cave",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    {
        "from": "W&OS - Center", "to": "W&OS - Root Node",
        "requires": [ { "anyOf": [
            { "item": "Grapple" },
            [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            [
                { "item": "Charged Strike" },
                { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
            ]
        ] } ],
        "ls_requires": [{ "item": "Ledge Grab" }] # parry hover
    }, # 2 T-dashes is enough, but that's out of logic
    { "from": "W&OS - Root Node", "to": "W&OS - Right Exit", "requires": [ { "item": "Charged Strike" } ] }, # one-way dragon boat ride
    # Thunder Buster and Cloud Piercer S arrows do *not* work on the CS bell, it really has to be CS here

    # YC's bottom right exit is blocked by a door until you do the 2nd GH hack to drain W&OS's yellow water, or ER forces it open.
    { "from": "W&OS - Left Exit", "to": "Yinglong Canal - Right Exit Forced Open By ER", "requires": [],
      "portal_name": "WOS_LEFT_PORTAL", "bow_hovers": 2 },
    { "from": "Yinglong Canal - Right Exit Forced Open By ER", "to": "Yinglong Canal - Root Node", "requires": [] },
    {
        "from": "Yinglong Canal - Root Node",
        "to": "W&OS - Left Exit",
        "requires": [{"anyOf": [
            {"region": "Greenhouse - 3rd Waterfall Hack"},
            {"region": "Yinglong Canal - Right Exit Forced Open By ER"},
        ]}],
        "portal_name": "YC_RIGHT_PORTAL",
        "arrival_region": "Yinglong Canal - Right Exit Forced Open By ER"
    },

    { "from": "W&OS - Right Exit", "to": "Agrarian Hall - Root Node", "requires": [], "portal_name": "WOS_RIGHT_PORTAL" },
    { "from": "Agrarian Hall - Root Node", "to": "W&OS - Right Exit", "requires": [], "portal_name": "AH_RIGHT_ELEVATOR" },

    # Agrarian Hall
    { "from": "Agrarian Hall - Root Node", "to": "Agrarian Hall - After Goumang", "requires": [] }, # TODO: combat logic?
    { "from": "Agrarian Hall - After Goumang", "to": "Agrarian Hall - Root Node", "requires": [] },

    { "from": "Agrarian Hall - After Goumang", "to": "GoS (Entry) - Lower Right Exit", "requires": [], "portal_name": "AH_LEFT_PORTAL" },
    { "from": "GoS (Entry) - Lower Right Exit", "to": "Agrarian Hall - After Goumang", "requires": [], "portal_name": "GOSY_LOWER_RIGHT_PORTAL" },

    # Yinglong Canal
    {
        "from": "Yinglong Canal - Upper Exit", "to": "Yinglong Canal - Upper Caves",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    {
        "from": "Yinglong Canal - Upper Caves", "to": "Yinglong Canal - Upper Exit",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    { "from": "Yinglong Canal - Upper Caves", "to": "Yinglong Canal - Farmland Markings", "requires": [] }, # fall
    { "from": "Yinglong Canal - Farmland Markings", "to": "Yinglong Canal - Upper Caves", "requires": [ { "anyOf": [
        { "item": "Wall Climb" }, { "item": "Cloud Leap" }
    ] } ] },
    {
        "from": "Yinglong Canal - Farmland Markings", "to": "Yinglong Canal - Above Egg Cave",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" }, # jump into "Between Egg Cave and Farmland Markings" room and jump to upper platforms of it
            [
                { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Air Dash" } ] }, # get into the "Between ..." room somehow
                { "item": "Wall Climb" } # then climb the green wall in the "Between ..." room
            ]
        ] } ],
        "medium_requires": [ # T-dash to get into the "Between ..." room
            { "item": "Wall Climb" } # then WC is enough
        ],
        "ls_requires": [
            { "anyOf": [ # to get into the "Between ..." room without losing LS
                { "item": "Trick - Long Jump with Swift Runner" },
                { "item": "Air Dash" },
                { "item": "Trick - Bow Hover" }
            ] },
            { "item": "Ledge Grab" } # then wall slide instead of WC or CL
        ] # T-dash setup is fine here
    },
    { "from": "Yinglong Canal - Above Egg Cave", "to": "Yinglong Canal - Farmland Markings", "requires": [] }, # fall
    { "from": "Yinglong Canal - Above Egg Cave", "to": "Yinglong Canal - Egg Cave & Left Exit", "requires": [] }, # fall
    { "from": "Yinglong Canal - Egg Cave & Left Exit", "to": "Yinglong Canal - Above Egg Cave",
      "requires": [ { "item": "Cloud Leap" } ],
      "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Trick - Bow Hover"}, { "item": "Air Dash"} ]
      # obtain ledge storage then hover to the right below egg check, then vault over spikes and air dash, rest of climb is possible with vaults.
    },
    { "from": "Yinglong Canal - Farmland Markings", "to": "Yinglong Canal - Ledges Above Root Node", "requires": [] }, # fall
    { "from": "Yinglong Canal - Farmland Markings", "to": "Yinglong Canal - Root Node", "requires": [] }, # fall
    { "from": "Yinglong Canal - Root Node", "to": "Yinglong Canal - Ledges Above Root Node", "requires": [
        # this logic is for jumping from the lower roof to the left rock ledge; the others are all single jumps
        { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
    ] },
    { "from": "Yinglong Canal - Ledges Above Root Node", "to": "Yinglong Canal - Farmland Markings", "requires": [ { "anyOf": [
        { "item": "Grapple" },
        [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    ] } ] },
    { "from": "Yinglong Canal - Egg Cave & Left Exit", "to": "Yinglong Canal - Root Node", "requires": [ # climbing to hack point above one-way door
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Wall Climb" }, { "item": "Ledge Grab" } ] }
    ] },

    { "from": "Yinglong Canal - Egg Cave & Left Exit", "to": "TRC - Ground Floor & Exits", "requires": [], "portal_name": "YC_LEFT_PORTAL" },
    { "from": "TRC - Ground Floor & Exits", "to": "Yinglong Canal - Egg Cave & Left Exit", "requires": [], "portal_name": "TRC_RIGHT_PORTAL" },

    # Factory (Great Hall)
    { "from": "Factory (GH) - Right Exit", "to": "Factory (GH) - Lower Levels & Root Node", "requires": [ { "anyOf": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] } ] },
    { "from": "Factory (GH) - Lower Levels & Root Node", "to": "Factory (GH) - Right Exit", "requires": [] }, # fall
    { "from": "Factory (GH) - Lower Levels & Root Node", "to": "Factory (GH) - Lower Left Elevator", "requires": [] }, # fall
    { "from": "Factory (GH) - Lower Left Elevator", "to": "Factory (GH) - Lower Levels & Root Node", "requires": [ { "item": "Grapple" } ] },
    { "from": "Factory (GH) - Left Exit", "to": "Factory (GH) - Lower Levels & Root Node", "requires": [] }, # bridge only hackable from left side
    { "from": "Factory (GH) - Lower Levels & Root Node", "to": "Factory (GH) - Upper Left Elevator", "requires": [ { "item": "Unbounded Counter" } ] },
    {
        "from": "Factory (GH) - Lower Levels & Root Node", "to": "Factory (GH) - Hammer Brothers Roof",
        "requires": [ { "anyOf": [ # this is for the gap between two conveyor belts above the leftmost safety orb
            { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # T-dash
    },
    {
        "from": "Factory (GH) - Lower Levels & Root Node", "to": "Factory (GH) - Above Root Node",
        # from the rightmost safety orb's right platform, cloud leap is the only way to the higher middle platform
        "requires": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ],
        # from the hallway before the rightmost fire zone, do T-dash setup, ride the right platform back up to the hallway,
        # then bow hover out of the hallway until you can LS vault onto the higher platform
        "ls_requires": [ { "item": "Trick - Bow Hover" }, { "item": "Ledge Grab" } ]
    }, # from the middle safety orb, G AND AD AND CL AND WC (in that order) works, but is redundant with these other routes
    {
        "from": "Factory (GH) - Hammer Brothers Roof", "to": "Factory (GH) - Above Root Node",
        "requires": [ { "anyOf": [ { "item": "Wall Climb" }, { "item": "Cloud Leap" } ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Air Dash" }, # plus T-dash, using the enemies on HBRoof
            [
                { "item": "Trick - Bow Hover" },
                { "anyOf": [
                    { "item": "Grapple" }, # either we start hovering from higher platforms
                    { "item": "Ledge Grab" } # or we need to grab the ledge on the far side
                ] }
            ]
        ] } ],
        "ls_requires": [
            { "item": "Ledge Grab" } # T-dash setup using ledge on the right side of the roof, landing on the conveyer
            # then parry hover just high enough to grab the ledge on the far side
        ] # CL or AD setups would be redundant with non-LS logic
    },
    { "from": "Factory (GH) - Above Root Node", "to": "Factory (GH) - Hammer Brothers Roof", "requires": [] }, # fall
    { "from": "Factory (GH) - Above Root Node", "to": "Factory (GH) - Lower Levels & Root Node", "requires": [] }, # fall farther
    {
        "from": "Factory (GH) - Above Root Node", "to": "Factory (GH) - Upper Platforms of Nymph Puzzle Room",
        "requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # to rearrange the platforms
            { "anyOf": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] } # to actually climb onto them
        ],
        "ls_requires": [ # wall slide up either wall, then AD and CL onto the platform
            { "item": "Ledge Grab" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ]
    },
    { "from": "Factory (GH) - Lower Levels & Root Node", "to": "Factory (GH) - Platform Above Factory (Underground)", "requires": [] }, # fall
    { "from": "Factory (GH) - Platform Above Factory (Underground)", "to": "Factory (GH) - Lower Levels & Root Node", "requires": [ { "anyOf": [
        { "item": "Wall Climb" }, { "item": "Ledge Grab" }, { "item": "Cloud Leap" }
    ] } ] },

    {"from": "Factory (GH) - One-Way Return from Underground", "to": "Factory (GH) - Platform Above Factory (Underground)", "requires": [] }, # one-way door

    { "from": "Factory (GH) - Left Exit", "to": "OW - Root Node & Middle Exits", "requires": [], "portal_name": "FGH_LEFT_PORTAL" },
    { "from": "OW - Root Node & Middle Exits", "to": "Factory (GH) - Left Exit", "requires": [], "portal_name": "OW_MIDDLE_RIGHT_PORTAL" },

    { "from": "Factory (GH) - Platform Above Factory (Underground)", "to": "Factory (U) - Upper Right Exit", "requires": [],
      "portal_name": "FGH_BOTTOM_RIGHT_HOLE_PORTAL", "one_way_target_name": "FU_UPPER_RIGHT_HOLE_PORTAL" }, # one-way fall

    { "from": "Factory (U) - Upper Right Exit", "to": "Factory (GH) - One-Way Return from Underground", "requires": [], "portal_name": "FU_UPPER_RIGHT_SIDE_CAVE_PORTAL" },
    # due to the one-way door, this connection only matters to ER layout
    { "from": "Factory (GH) - One-Way Return from Underground", "to": "Factory (U) - Upper Right Exit", "requires": [], "portal_name": "FGH_BOTTOM_RIGHT_SIDE_CAVE_PORTAL" },

    { "from": "Factory (GH) - Lower Left Elevator", "to": "Factory (U) - Upper Elevator", "requires": [], "portal_name": "FGH_BOTTOM_LEFT_ELEVATOR" },
    { "from": "Factory (U) - Upper Elevator", "to": "Factory (GH) - Lower Left Elevator", "requires": [], "portal_name": "FU_TOP_LEFT_ELEVATOR" },

    { "from": "Factory (GH) - Upper Left Elevator", "to": "Factory (PA) - Lower Left Elevator", "requires": [], "portal_name": "FGH_TOP_LEFT_ELEVATOR" },
    # one-way elevator, so this reverse connection is logically redundant / only here to get ER'd
    { "from": "Factory (PA) - Lower Left Elevator", "to": "Factory (GH) - Upper Left Elevator", "requires": [
        { "region": "Factory (GH) - Upper Left Elevator" }
    ], "portal_name": "FPA_BOTTOM_LEFT_ELEVATOR" },

    # Factory (Underground)
    { "from": "Factory (U) - Upper Right Exit", "to": "Factory (U) - Upper Central Platform", "requires": [] }, # fall
    { "from": "Factory (U) - Upper Central Platform", "to": "Factory (U) - Upper Right Exit", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] },
    { "from": "Factory (U) - Upper Central Platform", "to": "Factory (U) - Kuiyan Arena", "requires": [] }, # fall to the right
    { "from": "Factory (U) - Kuiyan Arena", "to": "Factory (U) - Upper Central Platform", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }
    ] },
    { "from": "Factory (U) - Upper Central Platform", "to": "Factory (U) - Upper Elevator", "requires": [] }, # fall to the left
    { "from": "Factory (U) - Upper Elevator", "to": "Factory (U) - Upper Central Platform", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }
    ] },
    { "from": "Factory (U) - Kuiyan Arena", "to": "Factory (U) - Main Intersection", "requires": [] }, # hacking one-way door
    {
        "from": "Factory (U) - Main Intersection", "to": "Factory (U) - Broken Shanhai (with qi)",
        "requires": [ { "anyOf": [
            { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [
            { "item": "Charged Strike" },
            { "item": "Trick - Long Jump with Swift Runner" }
        ]
    },
    {
        "from": "Factory (U) - Main Intersection", "to": "Factory (U) - Broken Shanhai",
        "medium_requires": [] # T-dash
    },
    { "from": "Factory (U) - Broken Shanhai (with qi)", "to": "Factory (U) - Broken Shanhai", "requires": [] },
    {
        "from": "Factory (U) - Broken Shanhai", "to": "Factory (U) - Middle Right Exit",
        "requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] },
            { "anyOf": [
                { "item": "Tai-Chi Kick" }, # kinda tight, may revisit
                [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ]
            ] }
        ],
        "medium_requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }, # getting onto the ledge is the same
            { "anyOf": [
                [ { "item": "Cloud Leap" }, { "item": "Trick - Long Jump with Swift Runner" } ],
                { "item": "Trick - Bow Hover" }
            ] } # can't assume you have qi for T-dash since you may have already spent it reaching FU-BS
        ]
    },
    {
        "from": "Factory (U) - Broken Shanhai (with qi)", "to": "Factory (U) - Middle Right Exit",
        "medium_requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }, # getting onto the ledge is the same
            { "anyOf": [ # then to get across the big crystal pit you need T-dash and...
                { "item": "Charged Strike" },
                { "item": "Air Dash" },
                { "item": "Cloud Leap" }
            ] }
        ]
    },
    # we skip the BS <- MRE connection because MRE -> MI -> BS has weaker requirements (unless we want a precise TCK-only jump)
    {
        "from": "Factory (U) - Middle Right Exit", "to": "Factory (U) - Main Intersection",
        "requires": [ { "anyOf": [
            { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # T-dash
    }, # drop down to one-way door, then a long jump over spikes with a kick target
    { "from": "Factory (U) - Middle Right Exit", "to": "Factory (U) - Lower Right Exit", "requires": [] }, # fall
    { "from": "Factory (U) - Lower Right Exit", "to": "Factory (U) - Middle Right Exit", "requires": [ { "anyOf": [
        { "item": "Grapple" }, { "item": "Cloud Leap" }
    ] } ] },
    { "from": "Factory (U) - Main Intersection", "to": "Factory (U) - Root Node & Lower Elevator", "requires": [] }, # fall from ropes on left
    {
        "from": "Factory (U) - Root Node & Lower Elevator", "to": "Factory (U) - Main Intersection",
        "requires": [ { "anyOf": [
            { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ], # either CL up to the chest and ropes, or (AD OR CL) over the spikes to the statue
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            [ { "item": "Charged Strike" }, { "item": "Trick - Long Jump with Swift Runner" } ]
        ] } ]
    }, # in RN&LE no enemies for a T-dash, and no ledge to store
    {
        "from": "Factory (U) - Upper Elevator", "to": "Factory (U) - Crystal Passage",
        "requires": [ { "anyOf": [
            { "item": "Air Dash" }, { "item": "Cloud Leap" }
        ] } ],
        "medium_requires": [] # T-dash
    },
    { "from": "Factory (U) - Crystal Passage", "to": "Factory (U) - Upper Elevator", "requires": [
        { "item": "Wall Climb" },
        { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
    ] },
    {
        "from": "Factory (U) - Root Node & Lower Elevator", "to": "Factory (U) - Crystal Passage",
        "requires": [
            { "item": "Wall Climb" },
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
        ],
        "medium_requires": [
            { "item": "Ledge Grab" }, # grab the top of the left green wall
            { "item": "Cloud Leap" } # need this to reach it without WC
            # CL also lets us get to other regions with qi sources, so although CL isn't enough to jump from the
            # ledge to the Crystal Passage platform, we can assume T-dash access in this case
        ]
    },
    { "from": "Factory (U) - Crystal Passage", "to": "Factory (U) - Root Node & Lower Elevator", "requires": [] }, # single jump is enough to clear the spikes
    { "from": "Factory (U) - Root Node & Lower Elevator", "to": "Factory (U) - Box After Laser", "requires": [
        { "item": "Air Dash" }, # to get past the laser
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] } # to get on top of the box
    ] },
    { "from": "Factory (U) - Box After Laser", "to": "Factory (U) - Root Node & Lower Elevator", "requires": [
        { "item": "Air Dash" } # in this direction, only the laser is a problem
    ] },
    { "from": "Factory (U) - Box After Laser", "to": "Factory (U) - Left Exit", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] } # more boxes
    ] },
    {
        "from": "Factory (U) - Left Exit", "to": "Factory (U) - Box After Laser",
        "requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" }, { "item": "Air Dash" } ] }
        ],
        "medium_requires": [] # 2 T-dashes (this is okay because both ledges have an enemy you can parry)
    },
    { "from": "Factory (U) - Left Exit", "to": "Factory (U) - Moving Boxes Left Side", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] } # for the ledge after climbing the rope
    ] },
    { "from": "Factory (U) - Moving Boxes Left Side", "to": "Factory (U) - Left Exit", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] } # same ledge the other way
    ] },
    {
        "from": "Factory (U) - Moving Boxes Left Side", "to": "Factory (U) - Moving Boxes Right Side",
        "requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # to toggle the box movement
            { "item": "Wall Climb" } # to ride the boxes
        ],
        "medium_requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # to toggle the box movement
            { "item": "Trick - Bow Hover" } # to hover between the boxes
        ],
        "ls_requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # to toggle the box movement
            { "item": "Cloud Leap" }, # only CS setup works here
            { "item": "Ledge Grab" } # to parry hover between the boxes
        ]
    },
    {
        "from": "Factory (U) - Moving Boxes Right Side", "to": "Factory (U) - Moving Boxes Left Side",
        # no need to toggle the box movement with nymph when we're going this way
        "requires": [ { "item": "Wall Climb" } ], # to ride the boxes
        "medium_requires": [ { "item": "Trick - Bow Hover" } ], # to hover between the boxes
        "ls_requires": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] # to parry hover between the boxes
    },
    { "from": "Factory (U) - Moving Boxes Right Side", "to": "Factory (U) - Upper Elevator", "requires": [] }, # one-way debris
    {
        "from": "Factory (U) - Upper Elevator", "to": "Factory (U) - Moving Boxes Right Side",
        "medium_requires": [
            { "item": "Trick - Break One-Way Barrier With Bow" },
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] } # the ledge is just barely too tall for a regular jump
        ]
    },
    # I could not get spider leap/wall slide into CS to work ^here, and this would've been the only place
    # it affected logic anyway, so definitely not worth adding "spider CS" to the list of medium tricks.

    { "from": "Factory (U) - Middle Right Exit", "to": "AM - Left Exit", "requires": [],
      "portal_name": "FU_MIDDLE_RIGHT_PORTAL", "bow_hovers": 2 },
    { "from": "AM - Left Exit", "to": "Factory (U) - Middle Right Exit", "requires": [],
      "portal_name": "AM_LEFT_PORTAL", "bow_hovers": 2 },

    { "from": "Factory (U) - Root Node & Lower Elevator", "to": "Factory (MR) - Right Elevator", "requires": [], "portal_name": "FU_BOTTOM_ELEVATOR" },
    { "from": "Factory (MR) - Right Elevator", "to": "Factory (U) - Root Node & Lower Elevator", "requires": [], "portal_name": "FMR_RIGHT_ELEVATOR" },

    { "from": "Factory (U) - Left Exit", "to": "OW - Lower Right Exit", "requires": [],
      "portal_name": "FU_LEFT_PORTAL", "bow_hovers": 1 },
    { "from": "OW - Lower Right Exit", "to": "Factory (U) - Left Exit", "requires": [],
      "portal_name": "OW_LOWER_RIGHT_PORTAL", "bow_hovers": 1 },

    # Outer Warehouse
    {
        "from": "OW - Lower Right Exit", "to": "OW - Activate Crates And Return",
        "requires": [
            { "item": "Wall Climb" }, # climbing up to the hack point hard requires this
            { "anyOf": [
                { "item": "Mystic Nymph: Scout Mode" }, # The crushers on the way back are intended to be disabled by Nymph
                { "item": "Cloud Leap" } # but CL and AD together let you stall a cycle to make it back without Nymph
            ] },
            # The lasers on the return trip hard require AD AND TCK, unless we expect players to figure out you can
            # ground dash through the lasers from tiny ledges. All other platforming gets absorbed by that requirement.
            { "item": "Air Dash" },
            { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Tai-Chi Kick" } ] }
        ],
        "medium_requires": [
            { "item": "Wall Climb" },
            { "item": "Trick - Bow Hover" }, # hover through the crushers on the return trip
            { "item": "Air Dash" },
            { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Tai-Chi Kick" } ] }
        ],
        "ls_requires": [
            { "item": "Ledge Grab" },
            { "item": "Cloud Leap" }, # triple jump replaces wall climb
            # the rest is the same
            { "item": "Air Dash" }
            # except we skip the (LG or TCK) and (Nymph or CL) because the triple jump already required LG and CL
        ]
    },
    { "from": "OW - Lower Right Exit", "to": "OW - Root Node & Middle Exits", "requires": [
        { "region": "OW - Activate Crates And Return" },
        { "anyOf": [ # to jump from the lower crate track to the upper one
            [ { "item": "Wall Climb" }, { "item": "Cloud Leap" } ],
            [ { "item": "Wall Climb" }, { "item": "Ledge Grab" } ],
            [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
        ] }
    ] },
    { "from": "OW - Root Node & Middle Exits", "to": "OW - Lower Right Exit", "requires": [] }, # fall down
    # The crates in the middle of OW are active without hacking the panel in the bottom left.
    # The crate track you start on goes to "OW: Enemy Gauntlet Room". On the way up you'll see another track on the left
    # that goes to "OW: Crusher Gauntlet", and a third track on the right that goes to "OW - Shortcut Elevator".
    {
        "from": "OW - Root Node & Middle Exits", "to": "OW - Shortcut Elevator",
        "requires": [
            { "item": "Wall Climb" },
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
        ],
        "medium_requires": [ {"item": "Wall Climb" } ]
        # T-Dash over to the other track instead of using CL or AD.
        # Swift Runner also works instead of a T-Dash but seems redundant.
    }, # I suspect this is possible without wall climb, but the crushers and unsafe crates make it totally impractical.
    { "from": "OW - Shortcut Elevator", "to": "OW - Root Node & Middle Exits", "requires": [] }, # hacking
    {
        "from": "OW - Root Node & Middle Exits", "to": "OW - Outside Enemy Gauntlet Room",
        "requires": [ { "anyOf": [
            { "location": "OW: Crusher Gauntlet" }, # one-way door
            { "item": "Wall Climb" }, # simply ride any box with a green side all the way
            [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] # or ride a safe-top box to the crusher,
            # Air Dash between the two crates to the left (assume both are red) and Cloud Leap to reach the ledge
        ] } ],
        "medium_requires": [ { "item": "Trick - Bow Hover" } ], # hover off to the edge of a safe crate to stall the crusher
        "ls_requires": [ { "item": "Ledge Grab" } ] # T-Dash setup at the crate spawn point, then hover as done for medium
        # this can be done itemless by waiting for two safe-top crates in a row and hopping between them
        # after the first crush, but I'd rather not require players to figure that out
    },
    {
        "from": "OW - Shortcut Elevator", "to": "OW - Robot",
        "requires": [
            { "item": "Grapple" },
            { "item": "Wall Climb" },
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
        ],
        # the parryable enemies up here tend to get themselves killed, and even with UC the turrets are single-use only,
        # so I'd rather not include T-dash routes here
        "medium_requires": [
            { "item": "Grapple" },
            { "item": "Wall Climb" },
            # replacing AD or CL here requires a CS-dash and SR *and* LG at the end
            { "item": "Charged Strike" },
            { "item": "Trick - Long Jump with Swift Runner" }, # or a slight coyote jump, but we're trying to keep those OoL
            { "item": "Ledge Grab" }
        ],
        "ls_requires": [
            { "item": "Ledge Grab" }, { "item": "Cloud Leap" }, # triple jump, and climbing over boxes on the top floor
            { "anyOf": [ # there are 2 ways to exploit triple jump here
                # 1: grapple normally, skip WC with triple jump, grapple normally again
                { "item": "Grapple" },
                [ # 2: set up LS first, then:
                    { "item": "Air Dash" }, # first grapple skip: from a moving boxe on the left jump + AD + CL
                    { "item": "Wall Climb" } # normally
                    # finally use triple jump for second grapple skip
                ]
                # T-dash could replace AD but again T-dash is out of logic here
                # AD + CL over boxes can skip using LG there, but the box can be destroyed permanently, and we need LG anyway
            ] },
        ]
    },
    { "from": "OW - Robot", "to": "OW - Upper Left Exit", "requires": [] }, # hacking, one-way robot-breakable box

    # OW's *left* middle exit
    { "from": "OW - Root Node & Middle Exits", "to": "Yangu Hall - Right Exit", "requires": [], "portal_name": "OW_MIDDLE_LEFT_PORTAL" },
    { "from": "Yangu Hall - Right Exit", "to": "OW - Root Node & Middle Exits", "requires": [], "portal_name": "YH_RIGHT_PORTAL" },

    { "from": "OW - Upper Left Exit", "to": "IW - Right Exit", "requires": [], "portal_name": "OW_UPPER_LEFT_CRATES" },
    { "from": "IW - Right Exit", "to": "OW - Upper Left Exit", "requires": [], "portal_name": "IW_RIGHT_CRATES" },

    # Inner Warehouse
    {
        "from": "IW - Right Exit", "to": "IW - Root Node",
        "requires": [ { "item": "Wall Climb" } ],
        "ls_requires": [{ "item": "Ledge Grab" }] # wall slide with T-dash setup
    },
    { "from": "IW - Root Node", "to": "IW - Right Exit", "requires": [] }, # fall
    { "from": "IW - Root Node", "to": "IW - Upper Right Hack Point", "requires": [ { "item": "Wall Climb" } ] },
    { "from": "IW - Root Node", "to": "IW - Upper Right Statue", "requires": [ { "item": "Wall Climb" } ] },
    # these crates are moving in the opposite direction we want to go, and even CL + LS tricks is not enough vertical
    # to do this without wall climbing the sides, so in this case the logic really is just WC
    {
        "from": "IW - Root Node", "to": "IW - Above Frogs",
        "ls_requires": [
            { "item": "Ledge Grab" }, # wall slide to 2nd platform, T-dash setup viable with crates right of node
            { "anyOf": [ # after the wall slide, single jump is not enough to reach the other ledge
                { "item": "Cloud Leap" }, { "item": "Air Dash" }, { "item": "Charged Strike" }
            ] }
            # from this direction you won't have the usual crates on the right to ride up to the 3rd level
            # so lower the shortcut rope, do a T-dash setup off the 2nd platform's ledge and climb back up,
            # then LS vault onto the crates on the *left* to reach the 3rd platform
        ]
    },
    {
        "from": "IW - Upper Right Statue", "to": "IW - Above Frogs",
        "requires": [ { "anyOf": [ # to cross the gap after dropping down through the grapple platform
            { "item": "Cloud Leap" },
            { "item": "Air Dash" },
            { "item": "Ledge Grab" }
        ] } ],
        "medium_requires": [] # T-dash
    },
    {
        "from": "IW - Above Frogs", "to": "IW - Upper Right Statue",
        "requires": [
            { "anyOf": [ # to cross the gap on the right side of the central platforms
                { "item": "Cloud Leap" },
                { "item": "Air Dash" },
                { "item": "Ledge Grab" }
            ] },
            { "item": "Grapple" }
        ],
        "medium_requires": [ # T-dash to cross the gap
            { "item": "Grapple" }
        ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # wall slide to bypass the grapple target
            { "anyOf": [ # still need to 1) set up LS and 2) cross the gap
                { "item": "Cloud Leap" }, # solves both, also allows triple jump instead of wall slide
                { "item": "Air Dash" }, # solves both
                { "item": "Trick - Long Jump with Swift Runner" } # solves the gap, allowing T-dash LS setup
            ] }
        ]
    },
    { "from": "IW - Above Frogs", "to": "IW - Root Node", "requires": [] }, # fall
    { "from": "IW - Above Frogs", "to": "IW - Bottom Left", "requires": [ { "item": "Wall Climb" } ] },
    # since you need the crate to shield you from lasers, there's no getting around WC here (without invuln abuse)
    {
        "from": "IW - Above Frogs", "to": "IW - Upper Left",
        "requires": [ # here we can get away without WC by simply lowering the rope before the crushers hit us
            { "item": "Mystic Nymph: Scout Mode" }, # to lower rope
            { "item": "Tai-Chi Kick" }
        ],
        "ls_requires": [ # don't go down at all; CL + LS vault straight to the upper left ledge
            { "item": "Ledge Grab" },
            { "item": "Cloud Leap" }
        ] # the shielded beetle can get obnoxious if you don't have CS yet, but not a blocker
    },
    {
        "from": "IW - Upper Left", "to": "IW - Tao Fruit",
        "requires": [ { "item": "Wall Climb" } ], # ride the crates as intended
        # the crusher can also barely be skipped with AD AND CL to the next crate, but IMO it's too tight for vanilla
        "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] # triple jump before the crusher hits you
    },

    { "from": "IW - Root Node", "to": "BR - Upper Exit", "requires": [
        # 1st terminal is near root node, reachable with only single jumps, rope and hacking
        # 1st terminal itself only requires hacking 2
        { "region": "IW - Bottom Left" } # also hacking 2
    ], "portal_name": "IW_BOTTOM_ELEVATOR" },
    { "from": "BR - Upper Exit", "to": "IW - Root Node", "requires": [], "portal_name": "BR_TOP_ELEVATOR" },

    # Boundless Repository
    { "from": "BR - Upper Exit", "to": "BR - Root Node", "requires": [] }, # TODO: combat logic?
    { "from": "BR - Root Node", "to": "BR - Upper Exit", "requires": [] }, # TODO: combat logic?
    { "from": "BR - Root Node", "to": "BR - Gauntlet Part 1 (Before Chest)", "requires": [] },
    {
        "from": "BR - Gauntlet Part 1 (Before Chest)", "to": "BR - Gauntlet Part 1 (After Chest)",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" },
            [ { "item": "Air Dash" }, { "item": "Wall Climb" }, { "item": "Ledge Grab" } ]
        ] } ],
        "medium_requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }
        ] # T-dashes cover all but the final ledge
    },
    { "from": "BR - Gauntlet Part 1 (After Chest)", "to": "BR - Gauntlet Part 2 (Before Laser Hallway)", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Wall Climb" } ] }
    ] }, # a short green wall is the only obstacle for the rest of Part 1
    { "from": "BR - Gauntlet Part 2 (Before Laser Hallway)", "to": "BR - Gauntlet Part 2 (After Laser Hallway)", "requires": [
        { "item": "Wall Climb" } # much longer green wall, so there's finally no alternative to WC
    ] },
    { "from": "BR - Gauntlet Part 2 (After Laser Hallway)", "to": "BR - Finished Gauntlet", "requires": [
        # remaining Part 2 platforming is all doable with AD, among other stuff, but AD is hard-required later
        { "item": "Wall Climb" }, { "item": "Tai-Chi Kick" }, # the start of Part 3 immediately requires WC AND TCK
        # it is possible to replace the TCK with a "triple jump" (CL, LS vault, CL again) but you need to carry
        # Ledge Storage from part 2 and you only get one shot at this, so even LS logic won't mention it
        # WC is required again in Part 3 to stall between two horizontal lasers
        # the Part 3 rope to red tunnel platform jump requires AD on vanilla, but T-dash is an option there
        { "item": "Air Dash" }, # start of Part 4 has a vertical laser on a red floor, so AD is hard-required
        # WC is required again in Part 4 after the vertical laser
        { "item": "Grapple" } # for the Part 4 grapple shaft
        # wall slide *almost* works here, but unless you get a really fast slide Yanlao will just shoot you off
        # WC AND AD are required yet again when the very end of Part 4 puts a vertical laser between green walls
    ] }, # surprisingly, logic level makes no difference here
    { "from": "BR - Finished Gauntlet", "to": "BR - After Gauntlet", "requires": [] }, # simply walk out
    # This distinction between Finished and After is important because in ER,
    # you can reach After Gauntlet without doing the Gauntlet first.
    { "from": "BR - After Gauntlet", "to": "BR - Root Node", "requires": [] }, # shortcut door, matters in ER
    { "from": "BR - After Gauntlet", "to": "BR - Inside Vault", "requires": [
        { "region": "BR - Finished Gauntlet" }, # due to ER, we need to explicitly require actually finishing the gauntlet
        # Locks 1 and 2 are on the critical path itemless
        # Lock 3 requires CL OR AD (use the rising platform for AD)
        # Lock 4 requires clearing the shielded enemies; there are many options here but
        # AD to break the shield tower is the easiest since After Gauntlet already requires AD
        # In the end the only novel requirement is that lock 5 requires beating Yanlao first:
        { "region": "Yangu Hall - After Yanlao" } # AND hacking 3
    ] },

    { "from": "BR - After Gauntlet", "to": "Yangu Hall - Left Exit", "requires": [], "portal_name": "BR_RIGHT_PORTAL" },
    { "from": "Yangu Hall - Left Exit", "to": "BR - After Gauntlet", "requires": [], "portal_name": "YH_LEFT_PORTAL" },

    # Yangu Hall
    { "from": "Yangu Hall - Left Exit", "to": "Yangu Hall - After Yanlao", "requires": [] }, # TODO: combat logic?
    # the claw fight definitely expects WC, but seems doable without it
    { "from": "Yangu Hall - After Yanlao", "to": "Yangu Hall - Right Exit", "requires": [] },

    # Abandoned Mines
    {
        "from": "AM - Left Exit", "to": "AM - Under Left Exit Rope",
        "requires": [{ "item": "Grapple" }], # for slider
        "medium_requires": [{ "item": "Trick - Bow Hover" }, { "item": "Cloud Leap" }],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # parry hover
    },
    {
        "from": "AM - Under Left Exit Rope", "to": "AM - Left Exit",
        "requires": [{ "item": "Grapple" }], # for slider
        "medium_requires": [{"item": "Trick - Bow Hover"}] # this side is slightly higher so no need for CL
        # but this side has no ledge for ledge storage
    },
    {
        "from": "AM - Under Left Exit Rope", "to": "AM - Spinner Above Left Exit",
        "requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # for rope and lights
            { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] } # slightly high jump after rope
        ],
        "medium_requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # for rope and lights
            { "item": "Trick - Bow Hover" } # from the rope platform, skipping the slightly high jump
        ]
    },
    { "from": "AM - Spinner Above Left Exit", "to": "AM - Under Left Exit Rope", "requires": [] },  # fall down
    {
        "from": "AM - Spinner Above Left Exit", "to": "AM - Bottom Left Entrance to Central Cavern",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, # for slider
            # bypass the slider by jumping up to the ledge
            [ { "item": "Cloud Leap" }, { "item": "Air Dash" }, { "item": "Ledge Grab" } ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Grapple" },  # for slider
            # From spinner platform: T-dash to replace air dash and jump up to ledge
            [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ],
            # From slightly higher platform left of the spinner, skipping ledge grab is possible with:
            [
                { "item": "Cloud Leap" },
                { "item": "Air Dash" },  # also T-dash
                { "anyOf": [ { "item": "Trick - Long Jump with Swift Runner" }, { "item": "Charged Strike" } ] }
            ]
        ] } ]
    },
    { "from": "AM - Bottom Left Entrance to Central Cavern", "to": "AM - Spinner Above Left Exit", "requires": [] },  # fall down
    {
        "from": "AM - Spinner Above Left Exit", "to": "AM - Chest Above Left Exit",
        "requires": [ { "anyOf": [
            { "item": "Grapple" },  # use the grapple point as intended (NOT the slider)
            { "item": "Cloud Leap" }  # or jump up
        ] } ]
    },
    {
        "from": "AM - Bottom Left Entrance to Central Cavern", "to": "AM - Chest Above Left Exit",
        "medium_requires": [{ "item": "Trick - Bow Hover" }],
        "ls_requires": [{ "item": "Air Dash" }, { "item": "Ledge Grab" }] # parry hover with AD setup
    },
    {
        "from": "AM - Bottom Left Entrance to Central Cavern", "to": "AM - Root Node",
        # for two slightly long jumps over spikes
        "requires": [ { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Long Jump with Swift Runner" },
            { "item": "Charged Strike" }
            # bow hover also works, but is OoL in this direction because you might not have any shots left
        ] } ]
    },
    {
        "from": "AM - Root Node", "to": "AM - Bottom Left Entrance to Central Cavern",
        "requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # for lights
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } # for two slightly long jumps over spikes
        ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Long Jump with Swift Runner" },
            { "item": "Charged Strike" },
            { "item": "Trick - Bow Hover" }
        ] } ]
    }, # LS parry hover works both ways, but no one to parry for T-dash setup, so AD OR CL setup makes it redundant
    { "from": "AM - Root Node", "to": "AM - Platforms Left of Root Node", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }, # for lights
        # the little rock platform needs LG OR AD OR CL, but that's redundant because:
        { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } # from rock platform to wooden platforms
    ] },
    {
        "from": "AM - Platforms Left of Root Node", "to": "AM - Yinyue Arena",
        "requires": [
            { "item": "Grapple" }, # to reach the rock ledge up and left of "Platforms Left of Root Node"
            { "item": "Air Dash" }, # twice between spikes to reach the light switch (CL falls under out-of-logic darkroom navigation)
            { "item": "Mystic Nymph: Scout Mode" } # to flick the light switch
        ],
        "medium_requires": [
            { "item": "Cloud Leap" }, { "item": "Air Dash" }, # and T-dash bypasses grapple slides
            { "item": "Mystic Nymph: Scout Mode" } # to flick the light switch
        ]
    }, # T-dash/bow hover/parry hover can't skip the AD requirement since you need to AD twice in the spikes, not just once
    # if we ever allowed darkroom navigation, then you could go straight up to Yinyue with CL OR LG after the Grapple part
    {
        "from": "AM - Platforms Left of Root Node", "to": "AM - Highest Light Spinner",
        "requires": [
            { "anyOf": [ { "item": "Wall Climb" }, { "item": "Cloud Leap" } ] } # climb to the light spinner
        ]
    },
    {
        "from": "AM - Highest Light Spinner", "to": "AM - Above Root Node",
        "requires": [
            # the spike gauntlet is long enough you simply need TCK for it on vanilla logic,
            { "item": "Tai-Chi Kick" },
            # but the 2nd and 3rd TCK targets are far enough apart you need something else to help
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }
        ],
        "medium_requires": [ { "anyOf": [
            [{ "item": "Trick - Bow Hover" }], # this is the only way to avoid using the TCK targets
            [ # T-dash allows for a route with neither AD nor CL (assuming WC was used to reach the spinner)
                { "item": "Grapple" }, # finally need to use the grapple target now that AD/CL aren't replacing it
                { "item": "Tai-Chi Kick" } # use the TCK targets as usual, T-dash between the 2nd and 3rd
            ]
        ] } ],
        "ls_requires": [
            { "item": "Ledge Grab" },
            { "anyOf": [
                { "item": "Cloud Leap" },
                { "item": "Wall Climb" } # T-Dash setup is only viable if you have wall climb
                # then parry hover over
                # dropping shortly before the zipline lands you safely on the way to the root node
            ] }
        ]
    },
    # no point doing the reverse connection since it'd be dark, and it's easier to fall down to root node
    { "from": "AM - Above Root Node", "to": "AM - Behind One-Way Barrier Next To Root Node", "requires": [] }, # fall
    { "from": "AM - Behind One-Way Barrier Next To Root Node", "to": "AM - Root Node", "requires": [] }, # break one-way barrier
    {
        "from": "AM - Root Node", "to": "AM - Behind One-Way Barrier Next To Root Node",
        "medium_requires": [ { "item": "Trick - Break One-Way Barrier With Bow" } ]
    },
    {
        "from": "AM - Behind One-Way Barrier Next To Root Node", "to": "AM - Above Root Node",
        "requires": [ { "anyOf": [
            [ { "item": "Wall Climb" }, { "item": "Ledge Grab" } ],
            { "item": "Cloud Leap" }
        ] } ]
    },
    { "from": "AM - Above Root Node", "to": "AM - Upper Right Exit", "requires": [ { "item": "Grapple" } ] },
    { # matters in ER
        "from": "AM - Upper Right Exit", "to": "AM - Above Root Node",
        "requires": [{"item": "Grapple"}], # the intended zipline
        "medium_requires": [{"item": "Trick - Bow Hover"}],
    },
    # AD or CL while blindly holding left does get you past the spikes onto one of the lower platforms,
    # which is technically not the same region as ARN, even if CL makes it easy to climb back up to ARN.
    {"from": "AM - Upper Right Exit", "to": "AM - Behind One-Way Barrier Next To Root Node", "requires": [{"anyOf": [
        {"item": "Air Dash"},
        {"item": "Cloud Leap"}
    ]}]}, # can also single jump and fall precisely in the dark, but I'd rather not include that
    {
        "from": "AM - Highest Light Spinner", "to": "AM - Upper Right Exit",
        "medium_requires": [{ "item": "Trick - Bow Hover" }],
        "ls_requires": [
            { "item": "Ledge Grab" },
            { "anyOf": [
                { "item": "Cloud Leap" },
                { "item": "Wall Climb" } # T-Dash setup is only viable if you have wall climb
                # then parry hover over
            ] }
        ]
    },
    { "from": "AM - Above Root Node", "to": "AM - Bottom Right",
        "requires": [
            { "anyOf": [
                { "item": "Air Dash" },
                { "item": "Cloud Leap" }
            ] }
        ],
       "medium_requires": [ { "item":  "Wall Climb" } ] # T-Dash with Qi from the enemy here requires Wall Climb to get back up
    },  # can also fall from the slide/grapple, but I'd rather not include that
    { "from": "AM - Bottom Right", "to": "AM - Tao Fruit", "requires": [ { "anyOf": [
        { "item": "Mystic Nymph: Scout Mode" } # to lower rope
    ] } ] },
    { "from": "AM - Tao Fruit", "to": "AM - After Tao Fruit",
        "requires": [
            { "item": "Air Dash" },
            { "item": "Grapple" }
        ], # this is *possible* with CL (AND grapple) instead, but very annoying
        "medium_requires": [
             { "item": "Grapple" } # T-dash replaces air dash, you obtain qi from enemy in bottom right
        ],
        "ls_requires": [
            # Wall slide up with CL then use CL, T-dash, air dash, and either CS or SR to skip the grapple line
            { "item": "Air Dash" },
            { "item": "Cloud Leap" },
            { "item": "Ledge Grab" },
            { "anyOf": [ { "item": "Charged Strike" }, { "item": "Trick - Long Jump with Swift Runner" } ] }
        ]
    },
    {
        "from": "AM - Bottom Right", "to": "AM - After Tao Fruit",
        "medium_requires": [{ "item": "Trick - Break One-Way Barrier With Bow" }]
    },
    {
        "from": "AM - After Tao Fruit", "to": "AM - Tao Fruit",
        "requires": [
            { "item": "Grapple" }, # Take the Zipline backwards
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } # and then Dash or jump through the spikes
        ],
        "medium_requires": [
            { "anyOf": [
                { "item": "Trick - Bow Hover" },  # Bow Hover past the Zipline and then T-Dash (or CS)
                [ { "item": "Grapple" }, { "item": "Charged Strike" } ] # Or replace AD or CL with CS after taking the Zipline
            ] },
        ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # Parry Hover replaces Bow Hover/Grapple
            { "anyOf": [
                { "item": "Air Dash" }, # then we need either of these two because T-Dash setup for LS leaves us without Qi
                { "item": "Cloud Leap" }, # and either of these being required to pass the spikes can also do LS setup
                { "item": "Charged Strike" } # this variation is a little more tight than the above but still very feasible
            ] }
        ]
    },

    { "from": "UC - Left Exit", "to": "AM - Upper Right Exit Forced Open By ER", "requires": [], "portal_name": "UC_LEFT_PORTAL" },
    { "from": "AM - Upper Right Exit Forced Open By ER", "to": "AM - Upper Right Exit", "requires": [] },
    {
        "from": "AM - Upper Right Exit",
        "to": "UC - Left Exit",
        "requires": [{"anyOf": [
            {"item": "Abandoned Mines Access Token"},
            {"region": "AM - Upper Right Exit Forced Open By ER"},
        ]}],
        "portal_name": "AM_RIGHT_PORTAL",
        "arrival_region": "AM - Upper Right Exit Forced Open By ER",
        "bow_hovers": 1
    },

    # Prison
    # Because Prison has a single-use entrance in the form of the Jiequan 1 fight and cutscene,
    # we can't let you leave until you've activated the root node, and we can't let you enter
    # until you have what you need to reach the root node.
    # So the logic for the Jiequan 1 event is a summary of what it takes to reach the root node from below.
    # We still need "real" regions because ER might let you arrive from the elevator.
    { "from": "Factory (GH) - Lower Levels & Root Node", "to": "Prison - Torture Room", "requires": [
        { "item": "Event - Jiequan 1 Fight Unlocked" } # see event logic for how you're expected to navigate Prison
    ] },

    {"from": "Prison - Torture Room", "to": "Prison - Lower Right Cells", "requires": [{
        "option": "prevent_weakened_prison_state",
        "true": [],  # single jump is fine
        "false": [{"anyOf": [
            {"item": "Cloud Leap"},
            {"item": "Mystic Nymph: Scout Mode"},  # to lower the rope on the far side
        ]}]
    }]},
    {"from": "Prison - Lower Right Cells", "to": "Prison - Middle Right Cell", "requires": [{ "anyOf": [
        {"item": "Cloud Leap"},
        {"item": "Grapple"}
    ]}]},
    {"from": "Prison - Middle Right Cell", "to": "Prison - Bottom Level Right Side", "requires": [{
        "option": "prevent_weakened_prison_state",
        "true": [{"anyOf": [
            {"item": "Cloud Leap"}, # solves gap and ledge
            [
                {"anyOf": [ # other solutions for gap
                    {"item": "Grapple"},
                    {"item": "Air Dash"} # since this is non-weakened logic
                ]},
                {"item": "Ledge Grab"} # only non-CL solution for ledge
            ]
        ]}],
        "false": [
            {"item": "Grapple"}, # since you can't use AD in weakened state, Grapple is the only option
            {"anyOf": [ # to get up the ledge after the gap
                {"item": "Cloud Leap"},
                {"item": "Ledge Grab"}
            ]}
        ]
    }]},

    {"from": "Prison - Bottom Level Right Side", "to": "Prison - Lower Right Cells", "requires": []},
    {"from": "Prison - Bottom Level Right Side", "to": "Prison - Torture Room", "requires": [
        {"item": "Mystic Nymph: Scout Mode"}, # one-way nymph hack door
    ]},

    {"from": "Prison - Bottom Level Right Side", "to": "Prison - Bottom Level Left Side", "requires": []}, # one-way drop
    {"from": "Prison - Bottom Level Left Side", "to": "Prison - Bottom Level Right Side", "requires": [
        {"item": "Cloud Leap"},
    ]}, # probably never matters, but might as well

    {"from": "Prison - Bottom Level Left Side", "to": "Prison - Lower Left Cells", "requires": [{
        "option": "prevent_weakened_prison_state",
        "true": [{ "anyOf": [
            {"item": "Cloud Leap"},
            {"item": "Air Dash"}
        ]}],
        "false": [
            {"item": "Cloud Leap"} # only way across the gap without using the nymph rope
        ]
    }]},
    {"from": "Prison - Bottom Level Left Side", "to": "Prison - Second Level", "requires": [
        {"item": "Mystic Nymph: Scout Mode"} # nymph rope
    ]},
    {"from": "Prison - Lower Left Cells", "to": "Prison - Second Level", "requires": [{
        "option": "prevent_weakened_prison_state",
        "true": [{ "anyOf": [
            {"item": "Cloud Leap"},
            {"item": "Air Dash"}
        ]}],
        "false": [
            {"item": "Cloud Leap"} # kinda tight, but it's the only option besides the nymph rope
        ]
    }]},

    {"from": "Prison - Lower Left Cells", "to": "Prison - Bottom Level Left Side", "requires": []}, # fall
    {"from": "Prison - Second Level", "to": "Prison - Lower Left Cells", "requires": []}, # single jump and fall
    {"from": "Prison - Second Level", "to": "Prison - Bottom Level Left Side", "requires": []}, # shortcut rope
    {"from": "Prison - Second Level", "to": "Prison - Bottom Level Right Side", "requires": []}, # shortcut rope

    {"from": "Prison - Second Level", "to": "Prison - Root Node", "requires": [{ "anyOf": [
        {"item": "Mystic Nymph: Scout Mode"}, # the intended one-way nymph door
        {"item": "Cloud Leap"} # or use the platforms left of the node
    ]}]},

    # lots of falling down the right shaft
    {"from": "Prison - Root Node", "to": "Prison - Torture Room", "requires": []},
    {"from": "Prison - Root Node", "to": "Prison - Lower Right Cells", "requires": []},
    {"from": "Prison - Root Node", "to": "Prison - Middle Right Cell", "requires": []},
    {"from": "Prison - Root Node", "to": "Prison - Bottom Level Right Side", "requires": []},

    # Since you're starting at the root node, this connection can assume you're not weakened.
    {"from": "Prison - Root Node", "to": "Prison - Node Level Left of Portrait", "requires": [{"anyOf": [
        {"item": "Cloud Leap"},
        {"item": "Air Dash"},
    ]}]}, # grapple and TCK can theoretically help with the first gap, but not between the two ropes later
    {"from": "Prison - Second Level", "to": "Prison - Node Level Left of Portrait", "requires": [
        {"item": "Cloud Leap"} # the only way up here while weakened
    ]},
    # This connection is only relevant when ER + prevent_weakened_prison_state allows AD to work
    {"from": "Prison - Node Level Left of Portrait", "to": "Prison - Root Node", "requires": [{
        "option": "prevent_weakened_prison_state",
        "true": [{ "anyOf": [
            {"item": "Cloud Leap"},
            {"item": "Air Dash"}
        ]}],
        "false": [
            {"item": "Cloud Leap"}
        ]
    }]},

    # lots of falling from Node Level
    {"from": "Prison - Root Node", "to": "Prison - Second Level", "requires": []},
    {"from": "Prison - Node Level Left of Portrait", "to": "Prison - Second Level", "requires": []},
    {"from": "Prison - Node Level Left of Portrait", "to": "Prison - Warden Arena", "requires": []},

    {"from": "Prison - Warden Arena", "to": "Prison - After Warden Arena", "requires": []}, # combat & one-way hack door
    {"from": "Prison - After Warden Arena", "to": "Prison - Kanghui Level", "requires": [{ "anyOf": [
        {"item": "Cloud Leap"},
        {"item": "Grapple"}
    ]}]},

    # finally, falling from Kanghui Level
    {"from": "Prison - Kanghui Level", "to": "Prison - Node Level Left of Portrait", "requires": []}, # shortcut rope
    {"from": "Prison - Kanghui Level", "to": "Prison - After Warden Arena", "requires": []},

    # no combat logic for the Kanghui fight itself

    { "from": "Prison - Kanghui Level", "to": "Factory (MR) - Left Elevator", "requires": [], "portal_name": "PRISON_ELEVATOR" },
    # one-way elevator, so this reverse connection is logically redundant / only here to get ER'd
    { "from": "Factory (MR) - Left Elevator", "to": "Prison - Kanghui Level", "requires": [
        { "region": "Prison - Kanghui Level" }
    ], "portal_name": "FMR_LOWER_LEFT_ELEVATOR" },

    # Factory (Machine Room)
    {
        "from": "Factory (MR) - Left Elevator", "to": "Factory (MR) - Walking Chest Above Green Pillar",
        "requires": [
            { "item": "Wall Climb" }, # partway up the pillar
            { "anyOf": [ { "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" }, { "item": "Air Dash" } ] }, # left to turret platform
            { "item": "Unbounded Counter" }, # to break through turret wall
            { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] } # final ledge up to walking chest platform
        ], # no parryable enemies for T-dash
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # or skip the whole green pillar area using a triple jump
    },
    { "from": "Factory (MR) - Walking Chest Above Green Pillar", "to": "Factory (MR) - Above Green Pillar", "requires": [] }, # fall
    { "from": "Factory (MR) - Above Green Pillar", "to": "Factory (MR) - Walking Chest Above Green Pillar", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] },
    {
        "from": "Factory (MR) - Left Elevator", "to": "Factory (MR) - Top of Green Pillar",
        "requires": [
            { "item": "Wall Climb" },
            { "anyOf": [ { "item": "Tai-Chi Kick" }, { "item": "Cloud Leap" } ] } # gap in the green wall
        ],
        "ls_requires": [
            { "item": "Cloud Leap" }, { "item": "Ledge Grab" } # two triple jumps
        ]
    },
    { "from": "Factory (MR) - Top of Green Pillar", "to": "Factory (MR) - Above Green Pillar", "requires": [
        { "item": "Unbounded Counter" }, { "item": "Grapple" }
    ] }, # CL + LS getup is barely not enough
    { "from": "Factory (MR) - Top of Green Pillar", "to": "Factory (MR) - Left Elevator", "requires": [] }, # fall
    { "from": "Factory (MR) - Top of Green Pillar", "to": "Factory (MR) - Disc Throwers Right of Green Pillar", "requires": [] }, # fall
    { "from": "Factory (MR) - Disc Throwers Right of Green Pillar", "to": "Factory (MR) - Top of Green Pillar", "requires": [ { "anyOf": [
        { "item": "Wall Climb" },
        [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    ] } ] },
    { "from": "Factory (MR) - Top of Green Pillar", "to": "Factory (MR) - Chest Right of Green Pillar", "requires": [
        { "item": "Unbounded Counter" } # the intended way through the turret wall
    ] },
    {
        "from": "Factory (MR) - Disc Throwers Right of Green Pillar", "to": "Factory (MR) - Chest Right of Green Pillar",
        # climb down the rope past the disc throwers, and then cross the long gap to the left to reach this chest
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            [
                { "item": "Cloud Leap" },
                { "anyOf": [ { "item": "Air Dash" }, { "item": "Charged Strike" } ] } # CS-dash
            ] # and T-dash
        ] } ],
        "ls_requires": [
            { "item": "Cloud Leap" }, # LS setup
            { "item": "Ledge Grab" } # parry hover
        ]
    },
    { "from": "Factory (MR) - Disc Throwers Right of Green Pillar", "to": "Factory (MR) - Root Node", "requires": [] }, # fall
    { "from": "Factory (MR) - Root Node", "to": "Factory (MR) - Disc Throwers Right of Green Pillar", "requires": [ { "anyOf": [
        [ { "item": "Unbounded Counter" }, { "item": "Wall Climb" } ], # do the whole obstacle course loop
        { "item": "Cloud Leap" } # or just grab the rope you came down
    ] } ] },
    { "from": "Factory (MR) - Above Green Pillar", "to": "Factory (MR) - Moving Platforms", "requires": [ { "anyOf": [
        { "item": "Air Dash" }, { "item": "Cloud Leap" }
    ] } ] }, # in practice this should be free, but collapsible platforms require us to assume the worst case
    # no T-dashes in logic because it's possible to get here from Left Elevator without passing a parryable enemy
    { "from": "Factory (MR) - Moving Platforms", "to": "Factory (MR) - Right Elevator", "requires": [] }, # fall, one-way door
    { "from": "Factory (MR) - Moving Platforms", "to": "Factory (MR) - Root Node", "requires": [] }, # fall farther

    # Factory (Production Area)
    { "from": "Factory (PA) - Lower Left Elevator", "to": "Factory (PA) - Root Node",
      "requires": [ { "item": "Wall Climb" } ],
      "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] # wall slide up the WC walls
    }, # AD setup can be used however it is 1 try as the only available ledge is too high to reach without CL
    { "from": "Factory (PA) - Root Node", "to": "Factory (PA) - Lower Left Elevator", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] }, # ledge storage can do one of the high jumps here, but not all of them
    {
        "from": "Factory (PA) - Root Node", "to": "Factory (PA) - Lower Left Fire Zone",
        "requires": [{ "item": "Mystic Nymph: Scout Mode" }], # to lower rope
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }, { "item": "Air Dash" }] # triple jump
    },
    { "from": "Factory (PA) - Lower Left Fire Zone", "to": "Factory (PA) - Lower Left Elevator", "requires": [] }, # one-way door
    {
        "from": "Factory (PA) - Lower Left Fire Zone", "to": "Factory (PA) - Lower Left Fire Zone Platforms",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" },
            [ { "item": "Air Dash" }, { "item": "Tai-Chi Kick" }, { "item": "Ledge Grab" } ]
        ] } ],
        "medium_requires": [{ "item": "Tai-Chi Kick" }] # T-dash for horizontal and TCK for vertical
    },
    {
        "from": "Factory (PA) - Lower Left Fire Zone Platforms", "to": "Factory (PA) - Chest Platform Below Sniper Zone",
        "requires": [ { "item": "Cloud Leap" } ],
        "medium_requires": [{ "item": "Tai-Chi Kick" }] # and T-dash
    },
    {
        "from": "Factory (PA) - Lower Left Fire Zone Platforms", "to": "Factory (PA) - Left Vents",
        "requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" }, { "item": "Tai-Chi Kick" } ] }
        ],
        "medium_requires": [] # T-dash
    },
    { "from": "Factory (PA) - Left Vents", "to": "Factory (PA) - Lower Left Fire Zone Platforms", "requires": [] },
    { "from": "Factory (PA) - Left Vents", "to": "Factory (PA) - Lower Left Elevator", "requires": [] }, # shortcut rope
    { "from": "Factory (PA) - Left Vents", "to": "Factory (PA) - Upper Left Fire Zone & Pharmacy", "requires": [] },
    {
        "from": "Factory (PA) - Upper Left Fire Zone & Pharmacy", "to": "Factory (PA) - Top Floor of Left Building",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" }, # the left side, above the little room of fire
            [ { "item": "Mystic Nymph: Scout Mode" }, { "item": "Grapple" } ] # AND hacking 3 # the right side, grappling up the shaft
        ] } ],
        "ls_requires": [
            { "item": "Air Dash" }, # only AD setup applies since there's nothing to parry, and CL is redundant with vanilla
            { "item": "Ledge Grab" } # either LS vault on the left or wall slide up the right
        ]
    },
    { "from": "Factory (PA) - Top Floor of Left Building", "to": "Factory (PA) - Cleared Top Floor of Left Building", "requires": [
        { "anyOf": [ # reach the hack point to clear the enemies
            [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ],
            [
                { "item": "Wall Climb" },
                { "item": "Tai-Chi Kick" },
                { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] }
            ] # this *could* be done with 2 T-dashes using the hackable statue for qi, but we're not requiring that lol
        ] }
    ] },
    {
        "from": "Factory (PA) - Cleared Top Floor of Left Building", "to": "Factory (PA) - Hacked Statue in Left Building",
        "requires": [ { "item": "Charged Strike" } ], # AND hacking to actually hack the statue
        "medium_requires": [ { "item": "Trick - Break CS Barrier With Bow" } ]
    },
    {
        "from": "Factory (PA) - Upper Left Fire Zone & Pharmacy", "to": "Factory (PA) - Chest Platform Below Sniper Zone",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" }, { "item": "Air Dash" }
        ] } ],
        "medium_requires": [{ "item": "Tai-Chi Kick" }] # for qi for a T-dash
    },
    { "from": "Factory (PA) - Upper Left Fire Zone & Pharmacy", "to": "Factory (PA) - Lower Left Fire Zone Platforms", "requires": [] },  # fall
    { "from": "Factory (PA) - Lower Left Fire Zone Platforms", "to": "Factory (PA) - Lower Left Fire Zone", "requires": [] },  # fall
    { "from": "Factory (PA) - Upper Left Fire Zone & Pharmacy", "to": "Factory (PA) - Pharmacy Interior", "requires": [
        { "region": "Factory (PA) - Hacked Statue in Left Building" },
        { "item": "Unbounded Counter" } # AND hacking is all you need for the fire zone statue
    ] },
    { "from": "Factory (PA) - Lower Left Fire Zone Platforms", "to": "Factory (PA) - Guard Production Station", "requires": [] }, # fall
    {
        "from": "Factory (PA) - Guard Production Station", "to": "Factory (PA) - Lower Left Fire Zone Platforms",
        "requires": [{ "item": "Grapple" }],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # setup using ledge left of node
    },
    { "from": "Factory (PA) - Guard Production Station", "to": "Factory (PA) - Root Node", "requires": [] }, # one-way door
    { "from": "Factory (PA) - Guard Production Station", "to": "Factory (PA) - Right Fire Zone & Wuqiang Arena",
        "requires": [
        { "item": "Mystic Nymph: Scout Mode" }, # to disable fire in the vents (one-way) to "sniper room"
        { "anyOf": [
            { "item": "Cloud Leap" },
            [ { "item": "Air Dash" }, { "item": "Tai-Chi Kick" }, { "item": "Grapple" } ]
        ] } ], # to traverse the "sniper room" up to the one-way door back to GPS
        "medium_requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # to disable fire
            # replace air dash with t-dash using qi from TCK
            { "item": "Tai-Chi Kick" },
            { "item": "Grapple" }
        ]
      },
    { "from": "Factory (PA) - Right Fire Zone & Wuqiang Arena", "to": "Factory (PA) - Guard Production Station", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }, # to reach the hallway above the "sniper room"
        { "item": "Mystic Nymph: Scout Mode" } # to open the "shortcut" door to GPS
    ] },
    { "from": "Factory (PA) - Right Fire Zone & Wuqiang Arena", "to": "Factory (PA) - Upper Elevator", "requires": [ { "anyOf": [
        # using the rope on the far side of the miniboss arena, you can reach the top of the arena itemless,
        # after which you only need to do the last two TCK target jumps
        { "item": "Cloud Leap" }, { "item": "Tai-Chi Kick" }
    ] } ] },
    { "from": "Factory (PA) - Upper Elevator", "to": "Factory (PA) - Right Fire Zone & Wuqiang Arena", "requires": [] }, # fall (matters in ER)
    { "from": "Factory (PA) - Right Fire Zone & Wuqiang Arena", "to": "Factory (PA) - Lower Right Exit", "requires": [] }, # fall
    { "from": "Factory (PA) - Lower Right Exit", "to": "Factory (PA) - Right Fire Zone & Wuqiang Arena", "requires": [
        { "item": "Ledge Grab" }
    ] },
    { "from": "Factory (PA) - Upper Elevator", "to": "Factory (PA) - Upper Left Fire Zone & Pharmacy", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Grapple" } ] }
    ] }, # one-way door

    { "from": "Factory (PA) - Lower Right Exit", "to": "Factory (GH) - Above Root Node", "requires": [], "portal_name": "FPA_BOTTOM_RIGHT_ELEVATOR" },
    # one-way elevator, so this reverse connection is logically redundant / only here to get ER'd
    { "from": "Factory (GH) - Above Root Node", "to": "Factory (PA) - Lower Right Exit", "requires": [
        { "region": "Factory (PA) - Lower Right Exit" }
    ], "portal_name": "FGH_TOP_RIGHT_ELEVATOR" },

    { "from": "Factory (PA) - Upper Elevator", "to": "Shengwu Hall - Root Node", "requires": [], "portal_name": "FPA_TOP_ELEVATOR" },
    # one-way elevator, so this reverse connection is logically redundant / only here to get ER'd
    { "from": "Shengwu Hall - Root Node", "to": "Factory (PA) - Upper Elevator", "requires": [
        { "region": "Factory (PA) - Upper Elevator" }
    ], "portal_name": "SH_ELEVATOR" },

    # Shengwu Hall
    { "from": "Shengwu Hall - Root Node", "to": "Shengwu Hall - After Jiequan", "requires": [ { "item": "Charged Strike" } ] }, # TODO: (more) combat logic?
    # "Trick - Break CS Barrier With Bow" doesn't apply here because Jiequan's shield recharges

    # Underground Cave + 95th Livestock Pen / Peach Blossom Village + Livestock Harvesting Platform
    {
        "from": "UC - Left Exit", "to": "UC - Upper Cave",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    {
        "from": "UC - Upper Cave", "to": "UC - Left Exit",
        "requires": [ { "item": "Charged Strike" } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    { "from": "UC - Upper Cave", "to": "UC - Camp", "requires": [] }, # fall
    { "from": "UC - Camp", "to": "UC - Upper Cave", "requires": [
        { "anyOf": [ { "item": "Wall Climb" }, { "item": "Cloud Leap" } ] }
    ] },
    { "from": "UC - Camp", "to": "Lieguan Arena", "requires": [] },
    {"from": "Lieguan Arena", "to": "UC - Camp", "requires": []},

    { "from": "Lieguan Arena", "to": "Galactic Dock - Left Exit", "requires": [], "portal_name": "PBV_EAST_RIGHT_PORTAL" }, # TODO: combat logic?
    # one-way connection, so this reverse connection is logically redundant / only here to get ER'd
    { "from": "Galactic Dock - Left Exit", "to": "Lieguan Arena", "requires": [], "portal_name": "GD_LEFT_PORTAL" },

    # Galactic Dock
    { "from": "Galactic Dock - Left Exit", "to": "Galactic Dock - Root Node & Right Exit", "requires": [] }, # one-way door

    # Grotto of Scriptures (Entry)
    { "from": "GoS (Entry) - Root Node", "to": "GoS (Entry) - Treasure Room", "requires": [ { "item": "Cloud Leap" } ] },
    {
        "from": "GoS (Entry) - Root Node", "to": "GoS (Entry) - Coffin",
        "requires": [ { "anyOf": [
            { "item": "Cloud Leap" }, { "item": "Air Dash" }, { "item": "Ledge Grab" }
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Long Jump with Swift Runner" },
            { "item": "Trick - Bow Hover" },
            { "item": "Charged Strike" }
        ] } ]
    }, # parry hover works but is redundant with vanilla logic
    {
        "from": "GoS (Entry) - Root Node", "to": "GoS (Entry) - Greenhouse",
        "medium_requires": [
            { "item": "Trick - Bow Hover" },
            { "item": "Cloud Leap" },
            { "item": "Ledge Grab" }
        ],
        "ls_requires": [
            { "item": "Ledge Grab" },
            { "anyOf": [ # no one to parry for T-dash, so LS tricks require either AD or CL setup
                { "item": "Air Dash" }, # wall slide
                { "item": "Cloud Leap" } # wall slide or triple jump
            ] } # if you have bow hover, you can also hover into an LS parry vault
        ]
    }, # "real elevator skip" in the ASS% speedrun is bow hover, parry vault, T-dash, AD, and 2 bow knockbacks
    { "from": "GoS (Entry) - Greenhouse", "to": "GoS (Entry) - Coffin", "requires": [] }, # fall
    {
        "from": "GoS (Entry) - Lower Right Exit", "to": "GoS (Entry) - Middle Caves & Lower Portals",
        "requires": [ { "anyOf": [
            { "item": "Wall Climb" }, # climb up the caves the obvious way
            [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] # or cross the yellow water into a portal
        ] } ],
        "medium_requires": [ { "anyOf": [ # more ways of crossing the yellow water into a portal
            { "item": "Trick - Bow Hover" },
            { "item": "Cloud Leap" }, # and T-dash
            { "item": "Air Dash" }, # and T-dash
            { "item": "Charged Strike" } # CS-dash and T-dash
        ] } ],
        "ls_requires": [{ "item": "Ledge Grab" }] # T-dash setup into parry hover
    },
    {
        "from": "GoS (Entry) - Middle Caves & Lower Portals", "to": "GoS (Entry) - Lower Right Exit",
        "requires": [ { "anyOf": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] }, # climb the ledge to the left
            [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] # or take the portal and cross the yellow water
        ] } ],
        "medium_requires": [] # T-dash
    },
    { "from": "GoS (Entry) - Middle Caves & Lower Portals", "to": "GoS (Entry) - Upper Caves", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Wall Climb" } ] }
    ] },
    { "from": "GoS (Entry) - Upper Caves", "to": "GoS (Entry) - Middle Caves & Lower Portals", "requires": [] }, # fall
    {
        "from": "GoS (Entry) - Upper Caves", "to": "GoS (Entry) - Below Elevator & Upper Cave Portals",
        "requires": [ { "anyOf": [
            { "item": "Charged Strike" }, # either go through the obvious CS barrier
            [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] # or jump to the top right platform with chests and portal
        ] } ],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    { "from": "GoS (Entry) - Below Elevator & Upper Cave Portals", "to": "GoS (Entry) - Upper Caves", "requires": [] }, # fall, portal, fall again
    { "from": "GoS (Entry) - Below Elevator & Upper Cave Portals", "to": "GoS (Entry) - Root Node", "requires": [] }, # one-way door
    { "from": "GoS (Entry) - Below Elevator & Upper Cave Portals", "to": "GoS (Entry) - Elevator", "requires": [
        { "item": "Cloud Leap" } # this is one of the big CL barriers in vanilla
    ] },
    { "from": "GoS (Entry) - Elevator", "to": "GoS (Entry) - Below Elevator & Upper Cave Portals", "requires": [] }, # fall
    { "from": "GoS (Entry) - Elevator", "to": "GoS (Entry) - Greenhouse", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] },
    { "from": "GoS (Entry) - Greenhouse", "to": "GoS (Entry) - Elevator", "requires": [] }, # walk through the portal and fall
    { "from": "GoS (Entry) - Elevator", "to": "GoS (Entry) - Upper Right Exit", "requires": [ { "item": "Cloud Leap" } ] },
    { "from": "GoS (Entry) - Upper Right Exit", "to": "GoS (Entry) - Elevator", "requires": [] }, # fall

    { "from": "GoS (Entry) - Root Node", "to": "Greenhouse - Root Node", "requires": [],
      "portal_name": "GOSY_LOWER_ELEVATOR_SHAFT", "one_way_target_name": "GREENHOUSE_TOP_ELEVATOR_SHAFT" }, # one-way fall (scripted on first visit)

    { "from": "GoS (Entry) - Upper Right Exit", "to": "GoS (East) - Lower Exit", "requires": [], "portal_name": "GOSY_UPPER_RIGHT_PORTAL" },
    { "from": "GoS (East) - Lower Exit", "to": "GoS (Entry) - Upper Right Exit", "requires": [],
      "portal_name": "GOSE_LOWER_PORTAL", "bow_hovers": 1 },

    # Grotto of Scriptures (East)
    { "from": "GoS (East) - Lower Exit", "to": "GoS (East) - Above Lower Exit", "requires": [ { "item": "Cloud Leap" } ] },
    { "from": "GoS (East) - Above Lower Exit", "to": "GoS (East) - Lower Exit", "requires": [] },
    { "from": "GoS (East) - Above Lower Exit", "to": "GoS (East) - Spike Ball Hall Floor", "requires": [] },
    {
        "from": "GoS (East) - Spike Ball Hall Floor", "to": "GoS (East) - Above Lower Exit",
        "requires": [ { "item": "Cloud Leap" } ],
        "ls_requires": [ # if you started at the node instead of the lower exit, then
            { "region": "GoS (East) - Root Node" }, # you can bring qi from the archers near the node
            { "item": "Ledge Grab" } # do T-dash setup on the way down, then LS vault at the ledge
        ]
    },
    {
        "from": "GoS (East) - Spike Ball Hall Floor", "to": "GoS (East) - Spike Ball Hall Platforms",
        "requires": [
            { "item": "Cloud Leap" }, # the spike balls are slightly too large to single jump over
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Grapple" } ] }
        ],
        "medium_requires": [{ "item": "Cloud Leap" }] # T-dash replaces AD
    }, # bow/parry hover works but are redundant
    { "from": "GoS (East) - Spike Ball Hall Platforms", "to": "GoS (East) - Spike Ball Hall Floor", "requires": [] }, # fall
    {
        "from": "GoS (East) - Spike Ball Hall Platforms", "to": "GoS (East) - Above Lower Exit", # T-dash setup on platforms above
        "ls_requires": [ { "item": "Trick - Bow Hover" }, { "item": "Ledge Grab" } ] # drop down, bow hover left into LS vault
    },
    { "from": "GoS (East) - Spike Ball Hall Platforms", "to": "GoS (East) - Root Node", "requires": [
        { "item": "Cloud Leap" }
    ] }, # tricks help with parts of this, but you'll still need to CL over at least one spike ball no matter what
    { "from": "GoS (East) - Root Node", "to": "GoS (East) - Spike Ball Hall Platforms", "requires": [] }, # fall
    { "from": "GoS (East) - Root Node", "to": "GoS (East) - Middle Exit", "requires": [] }, # fall and trigger spike ball
    { "from": "GoS (East) - Middle Exit", "to": "GoS (East) - Root Node", "requires": [
        { "region": "GoS (East) - Root Node" }, # a pillar blocks the middle exit until you trigger the spike ball
        { "item": "Cloud Leap" } # to jump up to the rope, and then from wooden platforms to node ledge
    ] },
    {
        "from": "GoS (East) - Root Node", "to": "GoS (East) - Outside Yin Jifu's Tomb",
        "requires": [
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } # fall slightly, use portal to the right
        ],
        "medium_requires": [] # T-dash
    },
    { "from": "GoS (East) - Outside Yin Jifu's Tomb", "to": "GoS (East) - Stone Carvings", "requires": [] }, # one-way door
    # we mostly ignore the logic for *exiting* YJ tomb regions, because this is the only way into any of them
    {
        "from": "GoS (East) - Outside Yin Jifu's Tomb", "to": "GoS (East) - Yin Jifu's Tomb",
        "requires": [
            { "anyOf": [ # jumping over the spikes in the upper right room
                [ { "item": "Air Dash" }, { "item": "Ledge Grab" } ],
                { "item": "Cloud Leap" }
            ] },
            { "item": "Tai-Chi Kick" } # for fighting the worms in the arena
        ],
        "medium_requires": [{ "item": "Trick - Break One-Way Barrier With Bow" }] # skip the arena fight
    },
    # The GG tomb regions have interesting connections from GoSW and YJ's tomb, so these have to be as thorough as usual
    { "from": "GoS (East) - Root Node", "to": "GoS (East) - Outside Guiguzi's Tomb", "requires": [
        { "item": "Cloud Leap" } # to the portal above and left of the root node
    ] }, # LS parry vault would work, but LS here needs CL setup
    { "from": "GoS (East) - Outside Guiguzi's Tomb", "to": "GoS (East) - Root Node", "requires": [] }, # portal, fall
    { "from": "GoS (East) - Outside Guiguzi's Tomb", "to": "GoS (East) - Upper Exit", "requires": [ { "item": "Cloud Leap" } ] },
    { "from": "GoS (East) - Upper Exit", "to": "GoS (East) - Outside Guiguzi's Tomb", "requires": [] }, # fall
    {
        "from": "GoS (East) - Outside Guiguzi's Tomb", "to": "GoS (East) - Stone Carvings",
        "requires": [{ "item": "Cloud Leap" }, { "item": "Grapple" }],
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }]
    },
    { "from": "GoS (East) - Stone Carvings", "to": "GoS (East) - Outside Guiguzi's Tomb", "requires": [] }, # fall through grapple platform
    {
        "from": "GoS (East) - Stone Carvings", "to": "GoS (East) - Upper Exit",
        "requires": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ],
        "ls_requires": [
            { "item": "Ledge Grab" },  # wall slide up and over the obstacle
            { "region": "GoS (East) - Outside Yin Jifu's Tomb" }, # the ledge used to obtain LS is in this region
            { "anyOf": [ # there's three different ways to get LS from that ledge:
                { "item": "Air Dash" }, # 1) simply do AD setup
                { "item": "Grapple" }, # 2) from Stone Carvings, drop down to the enemies, then grapple back up
                # 3) get qi from root node enemies, then cross the small gap to the portal to Outside Yin Jifu's Tomb
                { "item": "Charged Strike" },
                { "item": "Trick - Long Jump with Swift Runner" },
                { "item": "Trick - Bow Hover"},
            ] }
        ]
    },
    { "from": "GoS (East) - Upper Exit", "to": "GoS (East) - Stone Carvings", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] },
    { "from": "GoS (East) - Outside Guiguzi's Tomb", "to": "GoS (East) - Guiguzi's Tomb", "requires": [
        { "item": "Cloud Leap" }, # technically unnecessary if you start from Upper Exit, but
        # that implies teleporting/quit-and-reloading if you mess it up, so I'd rather not
        { "item": "Mystic Nymph: Scout Mode" } # to release the spike ball
    ] },

    { "from": "GoS (East) - Middle Exit", "to": "GoS (West) - Lower Right Exit Behind Pillar", "requires": [],
      "portal_name": "GOSE_MIDDLE_PORTAL" },
    { "from": "GoS (West) - Lower Right Exit Behind Pillar", "to": "GoS (East) - Middle Exit", "requires": [],
      "portal_name": "GOSW_MIDDLE_RIGHT_PORTAL" },

    { "from": "GoS (East) - Upper Exit", "to": "GoS (West) - Upper Right Exit", "requires": [],
      "portal_name": "GOSE_UPPER_PORTAL", "bow_hovers": 1 },
    { "from": "GoS (West) - Upper Right Exit", "to": "GoS (East) - Upper Exit", "requires": [], "portal_name": "GOSW_UPPER_RIGHT_PORTAL" },

    # Grotto of Scriptures (West)
    # First, the regions available "early", before completing enough of East Grotto to find the upper entrance
    # A pillar blocks GOSW_MIDDLE_RIGHT_PORTAL until you trigger the GoSE spike ball
    {"from": "GoS (West) - Lower Right Exit Behind Pillar", "to": "GoS (West) - Lower Right Elevator", "requires": [
        {"region": "GoS (East) - Root Node"},
    ]},
    {"from": "GoS (West) - Lower Right Elevator", "to": "GoS (West) - Lower Right Exit Behind Pillar", "requires": [
        {"region": "GoS (East) - Root Node"},
    ]},
    { "from": "GoS (West) - Lower Right Elevator", "to": "GoS (West) - Cixing Arena", "requires": [] }, # fall
    { "from": "GoS (West) - Cixing Arena", "to": "GoS (West) - Lower Right Elevator", "requires": [
        { "item": "Grapple" }, # to get out of the arena itself
        { "anyOf": [
            { "item": "Air Dash" }, # across the chasm to portal
            { "item": "Cloud Leap" } # up the wooden platforms
        ] }
    ] },
    {
        "from": "GoS (West) - Cixing Arena", "to": "GoS (West) - Cixing Arena Left Overlook",
        "requires": [{ "item": "Grapple" }]
    },
    {
        "from": "GoS (West) - Cixing Arena Left Overlook", "to": "GoS (West) - Lower Left Transporter",
        "requires": [{ "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] }],
        "medium_requires": [] # T-dashes
    },
    { "from": "GoS (West) - Lower Left Transporter", "to": "GoS (West) - Cixing Arena Left Overlook", "requires": [
        { "item": "Cloud Leap" } # the first rope after transporter hard requires CL,
        # middle -> right rope over the spikes doesn't work for me with AD alone (even though the reverse does),
        # and finally no grapple in this direction
    ] },
    { "from": "GoS (West) - Cixing Arena Left Overlook", "to": "GoS (West) - Cixing Arena", "requires": [] }, # fall
    {
        "from": "GoS (West) - Cixing Arena Left Overlook", "to": "GoS (West) - Lower Right Elevator",
        "medium_requires": [{ "item": "Trick - Bow Hover" }],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # CL setup into parry hover
    },
    {
        "from": "GoS (West) - Lower Right Elevator", "to": "GoS (West) - Cixing Arena Left Overlook",
        "medium_requires": [{ "item": "Trick - Bow Hover" }],
        #parry hover above the arena
        "ls_requires": [{ "item": "Ledge Grab" }] # You can cross the chasm with t-dash + ledge grab and obtain ledge storage

    },
    # And since these are also simple and isolated, we'll do the Lear's grave stuff next
    { "from": "GoS (West) - Cixing Arena", "to": "GoS (West) - Lear's Lecture Hall", "requires": [
        # to activate the door and force Cixing to spawn in defense
        { "location": "GoS (East): Examine Mural in Yin Jifu's Tomb" },
        { "location": "GoS (East): Examine Mural in Guiguzi's Tomb" },
        { "location": "GoS (West): Examine Mural in Luyan's Tomb" },
        # to defeat Cixing
        { "item": "Tai-Chi Kick" } # combat logic: specifically Cixing's crimson thrust combo needs kick IMO
    ] },
    {
        "from": "GoS (West) - Lear's Lecture Hall", "to": "GoS (West) - Lear's Grave",
        "requires": [{ "item": "Charged Strike" }],
        "medium_requires": [{ "item": "Trick - Break CS Barrier With Bow" }]
    },
    # You can also make it to the main rotational platforms area from this area with ledge storage triple jump
    {
        "from": "GoS (West) - Lower Right Elevator", "to": "GoS (West) - Lower Platform Rotation Button",
        # Drop from top platforms with ledge storage and t-dash below the rope platform to triple jump up
        "ls_requires": [{ "item": "Cloud Leap"}, {"item": "Ledge Grab"}]
    },
    # Now for the messy part of West Grotto: the semi-scripted progression from
    # upper right exit to Ji fight through the rotating platforms puzzle.
    # Remember that unlike vanilla we might be starting at the GoSW node.
    { "from": "GoS (West) - Upper Right Exit", "to": "GoS (West) - Spike Ball Chase", "requires": [] }, # just walk left
    { "from": "GoS (West) - Root Node", "to": "GoS (West) - Spike Ball Chase", "requires": [] }, # just walk right
    { "from": "GoS (West) - Spike Ball Chase", "to": "GoS (West) - Survived Spike Ball Chase", "requires": [
        # Because the tunnel collapses behind the spike ball, this jump is only logic-relevant when you're
        # first doing it to end the chase. So we get to assume the floor hasn't broken yet.
        { "item": "Cloud Leap" },
        { "anyOf": [ { "item": "Wall Climb" }, { "item": "Ledge Grab" } ] }
        # It's possible to stand on the breakable floor, wait for the spike ball to break it, then
        # fall to the left before the spike ball touches you. But we're keeping that out of logic.
    ] },
    { "from": "GoS (West) - Survived Spike Ball Chase", "to": "GoS (West) - Root Node", "requires": [] },
    { "from": "GoS (West) - Upper Right Exit", "to": "GoS (West) - Lower Platform Rotation Button", "requires": [
       { "region": "GoS (West) - Survived Spike Ball Chase" } # climb up rope after chase, take portal on the right, fall down
    ] },
    {
        "from": "GoS (West) - Lower Platform Rotation Button", "to": "GoS (West) - Upper Right Exit",
        "requires": [
            # rotate platforms to vertical
            { "item": "Wall Climb" } # climb up the platform / green wall on the right
            # go through portal, fall and walk right
        ],
        "ls_requires":[
            # rotate platforms to vertical
            { "item": "Ledge Grab"} # then obtain ledge storage and wall slide up the vertical platform
            # qi can be obtained from enemies on the right before rotating
        ]
    },
    { "from": "GoS (West) - Root Node", "to": "GoS (West) - Lower Platform Rotation Button", "requires": [] }, # fall and hold right
    { "from": "GoS (West) - Lower Platform Rotation Button", "to": "GoS (West) - Lower Right Elevator", "requires": [] }, # press button, fall, go right and open one-way door
    # This single region connection into SBR represents solving the rotating platforms puzzle
    {
        "from": "GoS (West) - Lower Platform Rotation Button", "to": "GoS (West) - Spike Ball Release",
        "requires": [
            # open one-way door to Lower Right Exits as described above, then reset and return here
            # walk all the way right, drop down where the shortcut rope is, then walk left through the now-open door
            { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } # to cross the spikes down here
            # continue left into the portal, then on the other side keep walking left to the hack point
        ],
        "medium_requires": [] # the statues allow T-dashing over both spike pits
    },
    { # since CL is all you need to reach SBR, this could be on the SBR connection instead, but this is more accurate
        "from": "GoS (West) - Root Node", "to": "GoS (West) - Luyan's Tomb",
        "medium_requires": [
            { "item": "Trick - Bow Hover" }, # from ground under the root node, left of the spike ball
            { "item": "Cloud Leap" }, # at the end of the hover, jump up to the little green wall
            { "item": "Wall Climb" }
        ],
        "ls_requires": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] # "triple jump": CL, LS vault, CL again
    },
    { "from": "GoS (West) - Spike Ball Release", "to": "GoS (West) - Luyan's Tomb", "requires": [
        # the portal at SBR lets you take shortcut ropes and more portals back and forth to the platform rotation button
        # to cross the gap, if you dropped the spike ball already
        { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] },
        { "item": "Wall Climb" } # to climb the vertical platform from the SBR side
    ] },
    { "from": "GoS (West) - Spike Ball Release", "to": "GoS (West) - Western Cliffs", "requires": [
        { "region": "GoS (West) - Survived Spike Ball Chase" } # can't release the spike ball if it's not here yet
    ] },
    { "from": "GoS (West) - Western Cliffs", "to": "GoS (West) - Above Western Cliffs", "requires": [
        { "item": "Cloud Leap" } # most jumps have alternatives, but the final jump around the westernmost outcrop is just CL
    ] }, # this is where any% runs do an enemy manip to skull kick, but we don't want that in logic
    { "from": "GoS (West) - Above Western Cliffs", "to": "GoS (West) - Root Node", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # to open the one-way door
    ] },
    { "from": "GoS (West) - Above Western Cliffs", "to": "GoS (West) - Upper Left Exit", "requires": [] }, # one-way bridge hack
    { "from": "GoS (West) - Root Node", "to": "GoS (West) - Lower Right Elevator", "requires": [] }, # fall, press button for vertical green platforms, fall, one-way door

    { "from": "GoS (West) - Lower Right Elevator", "to": "GoS (Entry) - Elevator", "requires": [],
      "portal_name": "GOSW_LOWER_RIGHT_ELEVATOR", "bow_hovers": 1 },
    # one-way elevator, so this reverse connection is logically redundant / only here to get ER'd
    { "from": "GoS (Entry) - Elevator", "to": "GoS (West) - Lower Right Elevator", "requires": [
        { "region": "GoS (West) - Lower Right Elevator" }
    ], "portal_name": "GOSY_UPPER_ELEVATOR", "bow_hovers": 1 },

    { "from": "GoS (West) - Lower Left Transporter", "to": "ED (Passages) - Lower Right Transporter", "requires": [],
      "portal_name": "GOSW_LOWER_LEFT_TRANSPORTER", "bow_hovers": 1 },
    { "from": "ED (Passages) - Lower Right Transporter", "to": "GoS (West) - Lower Left Transporter", "requires": [], "portal_name": "EDP_LOWER_RIGHT_TRANSPORTER" },

    { "from": "GoS (West) - Upper Left Exit", "to": "ED (Passages) - Upper Right Exit", "requires": [], "portal_name": "GOSW_UPPER_LEFT_PORTAL" },
    { "from": "ED (Passages) - Upper Right Exit", "to": "GoS (West) - Upper Left Exit", "requires": [], "portal_name": "EDP_UPPER_RIGHT_PORTAL" },

    # Ancient Stone Pillar
    # No root node in here, so no need for a 2nd region.
    { "from": "GoS (West) - Above Western Cliffs", "to": "Ancient Stone Pillar - Before Ji", "requires": [], "portal_name": "GOSW_BOSS_PORTAL" },
    { "from": "Ancient Stone Pillar - Before Ji", "to": "GoS (West) - Above Western Cliffs", "requires": [], "portal_name": "ASP_PORTAL" },
    {
        "from": "Ancient Stone Pillar - Before Ji", "to": "Ancient Stone Pillar - After Ji",
        "requires": [
            { "item": "Tai-Chi Kick" }, # or else Ji's divinations are a softlock
            {
                "option": "prevent_annoying_runbacks",
                "true": [{
                    "option": "randomize_entrances",
                    "true": [],
                    "false": [{ "item": "Mystic Nymph: Scout Mode" }]
                }],
                "false": []
            }
        ]
    }, # TODO: (more) combat logic?

    # Sky Tower
    {
        "from": "Sky Tower - Lower Exit", "to": "Sky Tower - Lower Chest",
        "requires": [ { "item": "Cloud Leap" } ],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Air Dash" }] # AD setup into LS vault solves the one CL jump
    },
    {
        "from": "Sky Tower - Lower Exit", "to": "Sky Tower - Lower Checkpoint Platform",
        "requires": [{ "item": "Cloud Leap" }, { "item": "Wall Climb" }],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Air Dash" }, { "item": "Wall Climb" }, { "item": "Grapple" }]
    },
    {
        "from": "Sky Tower - Lower Exit", "to": "Sky Tower - Middle Chest", # in case you lack Grapple and can't reach LCP
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Air Dash" }, { "item": "Wall Climb" }]
    },
    { "from": "Sky Tower - Lower Checkpoint Platform", "to": "Sky Tower - Lower Exit", "requires": [] }, # fall
    { "from": "Sky Tower - Lower Checkpoint Platform", "to": "Sky Tower - Lower Chest", "requires": [] }, # fall
    { "from": "Sky Tower - Lower Checkpoint Platform", "to": "Sky Tower - Middle Chest", "requires": [
        { "item": "Wall Climb" } # drop down from LCP, go right, then climb
    ] }, # ignore WC-less ways of dropping down from above, since you need WC to get this high on any logic
    {
        "from": "Sky Tower - Lower Checkpoint Platform", "to": "Sky Tower - Upper Checkpoint Platform",
        "requires": [
            { "item": "Cloud Leap" }, # LS tricks can skip one CL jump, but not all of them
            # for the green wall, laser and grapple point cluster: either WC OR G
            # then for the stack of 3 blue platforms: WC OR (CL AND LG) gets you from 1st to 2nd
            { "anyOf": [ # those simplify to:
                { "item": "Wall Climb" },
                [ { "item": "Grapple" }, { "item": "Ledge Grab" } ]
            ] }
        ],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Air Dash" }, { "item": "Wall Climb" }, { "item": "Grapple" }]
        # remember to *parry* vault over red links in the rope; slash vault doesn't cut it
    },
    # this is where the LS shenanigans end for our ST logic, because on UCP there's no way to set up another LS without CL
    # (...except carrying qi all the way up here from outside ST lol)
    { "from": "Sky Tower - Upper Checkpoint Platform", "to": "Sky Tower - Lower Checkpoint Platform", "requires": [] }, # fall
    {
        "from": "Sky Tower - Upper Checkpoint Platform", "to": "Sky Tower - Stowaway",
        "requires": [
            { "item": "Cloud Leap" }, # several of the little toggling platforms are spaced for CL
            { "item": "Wall Climb" }, # the green wall before the final ropes is mandatory
            # What's less clear-cut is how to get past the long red rope in the middle of the toggling platforms
            { "anyOf": [
                { "item": "Air Dash" }, # the intended solution is of course dashing through it
                { "item": "Ledge Grab" } # you can also fall below the rope, Cloud Leap around the other side of it, and grab onto the next platform
                # apparently this is possible with CL only, but I need CL + LG to make it feasible
            ] }
        ],
        "medium_requires": [ # an alternative solution to the long red rope is bow hovering between two of the toggling platforms below it
            {"item": "Trick - Bow Hover"},
            {"item": "Cloud Leap"},
            { "item": "Wall Climb" }, # the green wall before the final ropes is still mandatory
        ],
    },
    { "from": "Sky Tower - Stowaway", "to": "Sky Tower - Upper Checkpoint Platform", "requires": [] }, # fall
    {
        "from": "Sky Tower - Stowaway", "to": "Sky Tower - Upper Exit & Root Node",
        "requires": [
            { "item": "Mystic Nymph: Scout Mode" },
            { "item": "Grapple" }
        ],
        "ls_requires": [
            { "item": "Mystic Nymph: Scout Mode" },
            { "item": "Ledge Grab" }, # CL + LS vault replaces G
            { "item": "Cloud Leap" }
        ]
    },
    { "from": "Sky Tower - Upper Exit & Root Node", "to": "Sky Tower - Right Exit", "requires": [
        { "item": "Air Dash" } # since you have to cross the pink waterfall from the side with no platform
    ] }, # there is a tiny foothold you can use to ground dash, but (like OW) we won't put that in logic
    { "from": "Sky Tower - Right Exit", "to": "Sky Tower - Upper Exit & Root Node", "requires": [
        { "item": "Cloud Leap" },
        # in this direction, you need movement items to climb up the descending boxes, instead of simply riding one
        { "anyOf": [ { "item": "Wall Climb" }, { "item": "Ledge Grab" } ] }
    ] }, # AD AND WC is just barely possible, but since single jump + WC isn't, that's not intuitive enough IMO

    { "from": "Sky Tower - Upper Exit & Root Node", "to": "TRC - Upper Exit", "requires": [ { "item": "Elevator Access Token" } ] },

    { "from": "Sky Tower - Right Exit", "to": "ED (Passages) - Left Exit", "requires": [], "portal_name": "ST_RIGHT_PORTAL" },
    { "from": "ED (Passages) - Left Exit", "to": "Sky Tower - Right Exit", "requires": [],
      "portal_name": "EDP_LEFT_PORTAL", "bow_hovers": 2 },

    # Empyrean Dist. (Passages)
    {
        "from": "ED (Passages) - Left Exit", "to": "ED (Passages) - Top Of TCK Platform Tutorial Room",
        "requires": [
            { "anyOf": [
                { "item": "Grapple" }, # use the slider/zipline as intended
                { "item": "Air Dash" } # or CL + AD across the gap
            ] },
            { "item": "Cloud Leap" }, # up into the room after zipline
            { "item": "Tai-Chi Kick" } # CL + TCK required to reach the TCK platforms in the middle room
        ],
        "medium_requires": [
            { "item": "Trick - Bow Hover" }, # across first gap
            { "item": "Cloud Leap" },
            { "item": "Tai-Chi Kick" }
        ],
        "ls_requires": [
            { "item": "Ledge Grab" }, # parry hover
            { "item": "Cloud Leap" },
            { "item": "Tai-Chi Kick" }
        ]
    },
    {
        "from": "ED (Passages) - Top Of TCK Platform Tutorial Room", "to": "ED (Passages) - Left Exit",
        "requires": [ { "anyOf": [
            { "item": "Grapple" }, # use the slider/zipline as intended
            [{ "item": "Cloud Leap" }, { "item": "Air Dash" }] # or CL + AD across the gap
        ] } ],
        "medium_requires": [{ "item": "Trick - Bow Hover" }]
    },
    {
        "from": "ED (Passages) - Top Of TCK Platform Tutorial Room", "to": "ED (Passages) - Under Root Node",
        "requires": [
            { "anyOf": [
                { "item": "Grapple" }, # using the sliders/ziplines as intended
                # "just" CL + AD across the huge gaps between TCK targets
                [ { "item": "Tai-Chi Kick" }, { "item": "Air Dash" }, { "item": "Ledge Grab" }]
            ] }
        ],
        "medium_requires": [{ "item": "Trick - Bow Hover" }] # after dropping down a level
    },
    {
        "from": "ED (Passages) - Left Exit", "to": "ED (Passages) - Under Root Node",
        "requires": [
            # reach the second zipline without going up the TCK platform tutorial room
            { "item": "Grapple" },
            { "item": "Cloud Leap"},
            { "item": "Air Dash"}
        ],
        "medium_requires": [
            { "anyOf": [
                # bow hover past both ziplines (needs two arrows)
                # the second hover can be started from below the TCK platform tutorial room
                { "item": "Trick - Bow Hover" },
                # or reach the second zipline again, but this time T-dash replaces air dash
                [ { "item": "Grapple" }, { "item": "Cloud Leap" } ]
            ] }
        ],
        "ls_requires": [
            # parry hover to skip both ziplines instead of bow hover
            { "item": "Ledge Grab" },
            { "item": "Cloud Leap" } #cl is the only viable setup for ls here
        ]
    },
    {
        "from": "ED (Passages) - Under Root Node", "to": "ED (Passages) - Around Root Node",
        "requires": [
            { "item": "Wall Climb" },
            { "anyOf": [
                { "item": "Grapple" },
                { "item": "Cloud Leap" }
            ] }
        ],
        "ls_requires": [
            { "item": "Cloud Leap" },
            { "item": "Ledge Grab" } # CL into LS slash vault into ledge grab bypasses the green wall
        ]
    },
    { # without going through Under
        "from": "ED (Passages) - Top Of TCK Platform Tutorial Room", "to": "ED (Passages) - Around Root Node",
        "medium_requires": [
            { "item": "Trick - Bow Hover" },
            { "item": "Ledge Grab" } # just low enough you still need to grab the ledge left of node
        ],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # parry hover
    },
    {
        "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Top Of TCK Platform Tutorial Room",
        "requires": [ { "anyOf": [
            [ # take the sliders backwards as intended
                { "item": "Grapple" },
                { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Tai-Chi Kick" } ] }
            ],
            [ # skip grapple by using only the TCK targets
                { "item": "Tai-Chi Kick" },
                { "item": "Cloud Leap" },
                { "item": "Air Dash" }
            ]
        ] } ],
        "medium_requires": [ { "anyOf": [
            { "item": "Trick - Bow Hover" },
            [
                { "item": "Tai-Chi Kick" },
                { "item": "Cloud Leap" }
            ] # T-dashes replace AD, since TCKs give qi
        ] } ]
    },
    # TODO: needing 2 bow hovers from Left Exit to Root Node is a problem for entrance rando
    { "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Root Node", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" }, { "item": "Ledge Grab" } ] }
    ] },
    { "from": "ED (Passages) - Root Node", "to": "ED (Passages) - Around Root Node", "requires": [] }, # fall
    { "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Above Right Transporter", "requires": [
        { "item": "Grapple" } # zipline over the chasm
    ] },
    { "from": "ED (Passages) - Above Right Transporter", "to": "ED (Passages) - Around Root Node", "requires": [
        { "item": "Grapple" } # zipline over the chasm
    ] },
    { "from": "ED (Passages) - Above Right Transporter", "to": "ED (Passages) - Lower Right Transporter", "requires": [
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ] } # need to climb one of these box ledges
    ] },
    {
        "from": "ED (Passages) - Lower Right Transporter", "to": "ED (Passages) - Above Right Transporter",
        "requires": [{ "item": "Cloud Leap" }, { "item": "Tai-Chi Kick" }],
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }] # CL + LS vault up through the other platform
    },
    {
        "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Alcove Right of Root Node",
        "requires": [
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] }
        ],
        "medium_requires": [] # T-dash (use small elevator right of node to find a parryable sniper)
    },
    {
        "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Base Of Pink Waterfall Right Of Root Node",
        "requires": [{ "item": "Grapple" }],
        "medium_requires": [{ "item": "Cloud Leap" }, { "item": "Air Dash" }] # and T-dash (again, sniper near node)
    },
    {
        "from": "ED (Passages) - Base Of Pink Waterfall Right Of Root Node", "to": "ED (Passages) - Above Pink Waterfall Right Of Root Node",
        "requires": [ { "anyOf": [
            [ { "item": "Air Dash" }, { "item": "Wall Climb" } ], # the intended path around the pink waterfall
            { "item": "Cloud Leap" } # you have to hold up, but this does get you to the same platform
        ] }
    ] },
    { "from": "ED (Passages) - Above Pink Waterfall Right Of Root Node", "to": "ED (Passages) - Between Root Node & Tianshou Arena", "requires": [] }, # fall
    { "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Left Pink Pool", "requires": [
        { "item": "Grapple" }, # ziplines; the final jump can be CL OR TCK OR AD, but...
        { "item": "Air Dash" } # for the pink waterfall
    ] }, # ground dash AND CL can also bypass waterfall, that's out of logic for now
    {
        "from": "ED (Passages) - Top Of TCK Platform Tutorial Room", "to": "ED (Passages) - Left Pink Pool",
        "ls_requires": [
            { "item": "Ledge Grab" }, # wall slide directly up to the ledge at pool level
            { "item": "Cloud Leap" }, # AD/T-dash setups aren't viable here
            { "item": "Air Dash" } # for the pink waterfall
        ]
    },
    {
        "from": "ED (Passages) - Left Pink Pool", "to": "ED (Passages) - Above Left Pink Pool (Right)",
        "requires": [ { "item": "Tai-Chi Kick" } ]
    },
    {
        "from": "ED (Passages) - Above Left Pink Pool (Right)", "to": "ED (Passages) - Above Left Pink Pool (Left)",
        "requires": [
            { "item": "Tai-Chi Kick" },
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] } # one of the TCK switches is too far out to reach with a normal jump
        ],
        "medium_requires": [
            { "anyOf": [
                { "item": "Tai-Chi Kick" }, # T-Dash let's you reach the TCK switch instead of vanilla requirements
                # several options of skipping TCK
                { "item": "Trick - Bow Hover" },
                [ { "item": "Cloud Leap" }, { "item": "Air Dash" },
                    { "anyOf": [ { "item": "Trick - Long Jump with Swift Runner" }, { "item": "Charged Strike" } ] }
                # we can't require T-Dash for TCK-less methods due to there being no replenishable Qi source nearby without TCK
                ]
            ] }
        ]
    },
    {
        "from": "ED (Passages) - Above Left Pink Pool (Left)", "to": "ED (Passages) - Outside Tianshou Arena",
        "requires": [
            { "item": "Grapple" },
            { "item": "Cloud Leap" },
            { "item": "Air Dash" },
            { "item": "Tai-Chi Kick" } # next pink waterfall and TCK platform puzzle hard require CL AND AD AND TCK
        ],
        "medium_requires": [
            { "item": "Tai-Chi Kick" },
            # bypass ziplines using CL AND AD AND T-dash AND CS-dash
            { "item": "Cloud Leap" },
            { "item": "Air Dash" },
            { "item": "Charged Strike" }
        ], # bow hover works on the 1st zipline, but not the 2nd, so it's not relevant to medium
        "ls_requires": [
            { "item": "Tai-Chi Kick" },
            { "item": "Cloud Leap" }, # to set up LS above the first pink pool and on the TCK platforms above the second pool
            { "item": "Ledge Grab" }, # AD setup works for the second zipline, first setup requires CL
            # bypass the first zipline with a parry hover from the topmost TCK platform
            # then bypass the 2nd zipline with a wall slide followed by a CL over the final hazard
            { "item": "Air Dash" } # pink waterfall hard requires AD, also a T-dash using qi from the TCKs earlier or CL
        ]
    },
    {
        "from": "ED (Passages) - Outside Tianshou Arena", "to": "ED (Passages) - Above Left Pink Pool (Right)",
        "ls_requires": [
            { "item": "Ledge Grab" },
            { "item": "Cloud Leap" },
            { "item": "Air Dash" }
            # AD and T-Dash comfortably get you past the last Zipline as well, trivial with CL on top
            # Bow Hover gets you all the way to the left pool side as well but that is already accounted for by a right side to left side connection
        ]
    },
    { "from": "ED (Passages) - Outside Tianshou Arena", "to": "ED (Passages) - Between Root Node & Tianshou Arena", "requires": [] }, # shortcut rope
    { "from": "ED (Passages) - Between Root Node & Tianshou Arena", "to": "ED (Passages) - Around Root Node", "requires": [] }, # shortcut elevator
    {
        "from": "ED (Passages) - Between Root Node & Tianshou Arena", "to": "ED (Passages) - Outside Tianshou Arena",
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }] # triple jump
    },
    # these statues get their own regions because of multiple entrances and logic difficulty changes
    {
        "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Statue In Left Chasm",
        "requires": [ # jumping from slider to slider left of Root Node
            { "item": "Grapple" }, # take ziplines up to pink pool as usual
            { "item": "Cloud Leap" } # up to the highest zipline
        ],
        "medium_requires": [
            { "item": "Grapple" },
            { "anyOf": [
                [ # now instead of Cloud Leaping to the highest zipline, you can take the 2nd highest zipline to the right and:
                    { "item": "Charged Strike" }, # CS-dash
                    { "item": "Air Dash" } # and T-dash (qi from pink pool axe guy or sniper near root node)
                ],
                { "item": "Trick - Bow Hover" } # or we can just hover into the ledge
            ] },
            { "item": "Ledge Grab" } # and finally grab the ledge the statue is on
        ]
        # LS parry hover also works, but it turns out you need AD OR CL to reach the ledge by the pink pool anyway
        # (TCK would discard the LS), so LS logic ends up adding nothing new to vanilla + medium logic here
    },
    # You can however reach the left pink pool without grapple on LS logic
    {
        "from": "ED (Passages) - Left Pink Pool", "to": "ED (Passages) - Statue In Left Chasm",
        "ls_requires": [ #parry hover to reach the statue from the pool
            { "item": "Ledge Grab" },
            { "item": "Cloud Leap"}, # to obtain ledge storage from left side of pink pool
            { "item": "Air Dash" } # to dash past the waterfall on right side of pink pool

        ]
        # bow hover would work but all these abilities are needed to reach the pool without grapple anyways so it is redundant
    },
    {
        "from": "ED (Passages) - Statue In Left Chasm", "to": "ED (Passages) - Hack Statue In Left Chasm",
        "requires": [ { "item": "Charged Strike" } ], # and the statue itself has a shield
        "medium_requires": [ { "item": "Trick - Break CS Barrier With Bow" } ]
    },
    {
        "from": "ED (Passages) - Between Root Node & Tianshou Arena", "to": "ED (Passages) - Hack Statue Under Robot",
        "requires": [ { "item": "Unbounded Counter" } ] # and the statue itself has a hammer
    },
    # this region probably has no practical impact on logic, but let's map it out anyway
    {
        "from": "ED (Passages) - Around Root Node", "to": "ED (Passages) - Robot Hack Point",
        "requires": [
            { "item": "Grapple" },
            { "item": "Tai-Chi Kick" },
            { "item": "Wall Climb" },
            { "item": "Cloud Leap" },
            { "item": "Air Dash" }
        ],
        "medium_requires": [ # the ziplines can be skipped using AD AND CL AND T-dash and CS-dash
            { "item": "Cloud Leap" },
            { "item": "Air Dash" },
            { "item": "Charged Strike" }
        ] # since beetles aren't parryable, you only get T-dash for the 1st zipline
    },
    { "from": "ED (Passages) - Robot Hack Point", "to": "ED (Passages) - Between Root Node & Tianshou Arena", "requires": [
        { "item": "Mystic Nymph: Scout Mode" }
    ] },
    { "from": "ED (Passages) - Outside Tianshou Arena", "to": "ED (Passages) - Tianshou Arena", "requires": [
        { "item": "Mystic Nymph: Scout Mode" } # to disable the triple pink waterfall
    ] },
    { "from": "ED (Passages) - Tianshou Arena", "to": "ED (Passages) - Outside Tianshou Arena", "requires": [] }, # walk out
    { "from": "ED (Passages) - Tianshou Arena", "to": "ED (Passages) - Upper Elevator", "requires": [
        { "item": "Cloud Leap" }, { "item": "Grapple" } # after defeating Tianshou
    ] },
    { "from": "ED (Passages) - Upper Elevator", "to": "ED (Passages) - Upper Right Exit", "requires": [] }, # one-way door
    # in most speedruns, the rope storage setup known as "miner skip" is all about teleporting past ^this door
    { "from": "ED (Passages) - Upper Right Exit", "to": "ED (Passages) - Laser Gauntlet", "requires": [ { "item": "Tai-Chi Kick" } ] },
    {
        "from": "ED (Passages) - Laser Gauntlet", "to": "ED (Passages) - End Of Laser Gauntlet", # one-way door
        "requires": [
            { "item": "Grapple" },
            { "item": "Wall Climb" }
        ],
        "medium_requires": [
            { "anyOf": [ # skip zipline with...
                { "item": "Trick - Bow Hover" },
                [ # or CS-dash AND AD AND T-dash AND CL
                    { "item": "Cloud Leap" },
                    { "item": "Air Dash" },
                    { "item": "Charged Strike" }
                ]
            ] },
            { "item": "Wall Climb" } # we still need to cling to the 2nd green wall to wait for a laser
            # make the final jump over the red floor with T-dash if you used bow hover; if not you have CL+AD+CS
        ],
        "ls_requires": [
            { "item": "Cloud Leap" }, # setting up LS with AD or T-dash is probably possible but impractical here
            { "item": "Ledge Grab" }, # parry hover
            { "item": "Wall Climb" } # cling to the 2nd green wall to wait for a laser, then Cloud Leap over red floor
        ]
    },
    { "from": "ED (Passages) - End Of Laser Gauntlet", "to": "ED (Passages) - Above Right Transporter", "requires": [] }, # one-way door

    { "from": "ED (Passages) - Upper Elevator", "to": "ED (Living Area) - Root Node & Lower Elevator", "requires": [], "portal_name": "EDP_TOP_ELEVATOR" },
    { "from": "ED (Living Area) - Root Node & Lower Elevator", "to": "ED (Passages) - Upper Elevator", "requires": [], "portal_name": "EDLA_BOTTOM_ELEVATOR" },

    # Empyrean Dist. (Living Area)
    {
        "from": "ED (Living Area) - Root Node & Lower Elevator", "to": "ED (Living Area) - East Building Interior Part 1",
        "requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }], # AND hacking 2 to activate the lift
        "ls_requires": [{ "item": "Ledge Grab" }] # T-dash setup left of node into wall slide up the right edge of the map
    },
    {
        "from": "ED (Living Area) - Root Node & Lower Elevator", "to": "ED (Living Area) - East Building Rooftops",
        "ls_requires": [{ "item": "Ledge Grab" }] # wall slide even longer
    },
    { "from": "ED (Living Area) - East Building Interior Part 1", "to": "ED (Living Area) - East Building Interior Part 2", "requires": [
        { "item": "Cloud Leap" }
    ] }, # even LS is not enough because the final jump up to walking chest platform has nowhere to set up LS
    # reaching the hack point for the next elevator requires CL or 1 LS getup, so we don't need a "part 3" region
    { "from": "ED (Living Area) - East Building Interior Part 2", "to": "ED (Living Area) - Opera Theater", "requires": [] }, # one-way elevator
    {
        "from": "ED (Living Area) - Opera Theater", "to": "ED (Living Area) - East Building Rooftops",
        # the intended route: clinging to a series of small green walls over a long pink pool
        "requires": [{ "item": "Cloud Leap" }, { "item": "Air Dash" }, { "item": "Wall Climb" }],
        "medium_requires": [ { "anyOf": [
            [
                { "item": "Trick - Long Jump with Swift Runner" },
                { "item": "Cloud Leap" }, # CL first to maximize SR benefit
                { "item": "Air Dash" } # then T-dash and AD in either order
            ],
            [
                { "item": "Trick - Bow Hover" }, # hover over the pink pool; the arrow will also destroy the turrets
                { "item": "Cloud Leap" } # only for the rope at the end
            ]
        ] } ]
    }, # no LS logic since parry hover would be stopped by the turrets, and there's no good ledge here anyway
    { "from": "ED (Living Area) - Opera Theater", "to": "ED (Living Area) - Opera Theater Roofs", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] },
    { "from": "ED (Living Area) - Opera Theater Roofs", "to": "ED (Living Area) - East Building Rooftops", "requires": [] }, # fall
    { "from": "ED (Living Area) - East Building Rooftops", "to": "ED (Living Area) - East Building Interior Part 1", "requires": [] }, # fall
    {
        "from": "ED (Living Area) - East Building Rooftops", "to": "ED (Living Area) - East Building Rooftops Chest",
        "requires": [{ "item": "Mystic Nymph: Scout Mode" }], # to lower rope
        "ls_requires": [{ "item": "Cloud Leap" }, { "item": "Ledge Grab" }] # CL + LS vault
    },
    {
        "from": "ED (Living Area) - Opera Theater Roofs", "to": "ED (Living Area) - Tao Fruit",
        "medium_requires": [{"item": "Trick - Bow Hover"}],
        "ls_requires": [{"item": "Cloud Leap"}, {"item": "Ledge Grab"}]  # parry hover
    },
    {
        "from": "ED (Living Area) - East Building Rooftops Chest", "to": "ED (Living Area) - Tao Fruit",
        "requires": [{ "item": "Cloud Leap" }],
        "ls_requires": [
            { "item": "Mystic Nymph: Scout Mode" }, # if the rope has been lowered
            { "item": "Ledge Grab" }, # then you can do T-dash LS setup, climb rope back up, and LS vault to higher roof
            { "anyOf": [ # then long jump to the Tao Fruit building
                { "item": "Air Dash" },
                { "item": "Trick - Long Jump with Swift Runner" }
            ] }
        ]
    },
    { "from": "ED (Living Area) - Opera Theater", "to": "ED (Living Area) - Five Bells Room", "requires": [] }, # fall
    { "from": "ED (Living Area) - Five Bells Room", "to": "ED (Living Area) - Opera Theater", "requires": [ { "item": "Cloud Leap" } ] },
    # the rightmost bell is *just* low enough to grab its rope with single jump, but we won't expect players to find that
    { "from": "ED (Living Area) - Five Bells Room", "to": "ED (Living Area) - Backer Room", "requires": [ { "item": "Charged Strike" } ] }, # to ring the bells
    { "from": "ED (Living Area) - Five Bells Room", "to": "ED (Living Area) - Left Exit", "requires": [] }, # fall
    { "from": "ED (Living Area) - Left Exit", "to": "ED (Living Area) - Five Bells Room", "requires": [ { "item": "Cloud Leap" } ] },
    { "from": "ED (Living Area) - Left Exit", "to": "ED (Living Area) - Root Node & Lower Elevator", "requires": [] }, # one-way hacking 2 door

    { "from": "ED (Living Area) - Left Exit", "to": "ED (Sanctum) - Right Exit", "requires": [], "portal_name": "EDLA_LEFT_PORTAL" },
    { "from": "ED (Sanctum) - Right Exit", "to": "ED (Living Area) - Left Exit", "requires": [],
      "portal_name": "EDS_RIGHT_PORTAL", "bow_hovers": 1 },

    # Empyrean Dist. (Sanctum)
    { "from": "ED (Sanctum) - Right Exit", "to": "ED (Sanctum) - Below Root Node", "requires": [ { "item": "Air Dash" } ] },
    { "from": "ED (Sanctum) - Below Root Node", "to": "ED (Sanctum) - Right Exit", "requires": [ { "item": "Air Dash" } ] },
    {
        "from": "ED (Sanctum) - Right Exit", "to": "ED (Sanctum) - Root Node",
        "requires": [ { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } ],
        "medium_requires": [] # T-dash is safe/repeatable because there's a mutant on the elevator's top floor right side
    },
    {
        "from": "ED (Sanctum) - Root Node", "to": "ED (Sanctum) - Right Exit",
        "requires": [ { "anyOf": [ { "item": "Air Dash" }, { "item": "Cloud Leap" } ] } ],
        "medium_requires": [ { "anyOf": [ # no T-dash since there's no guaranteed qi source on this side
            { "item": "Trick - Long Jump with Swift Runner" },
            { "item": "Trick - Bow Hover" }
        ] } ]
    },
    {
        "from": "ED (Sanctum) - Root Node", "to": "ED (Sanctum) - Outside Nobility Hall",
        # use elevator shaft ledges (not in this region but reachable with CL alone) to do CL setup
        "ls_requires": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] # then triple jump up to the shortcut rope
    },
    { "from": "ED (Sanctum) - Right Exit", "to": "ED (Sanctum) - Monitoring Panel", "requires": [
        { "item": "Tai-Chi Kick" },
        { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ] }
    ] },
    { "from": "ED (Sanctum) - Monitoring Panel", "to": "ED (Sanctum) - East Rooftop", "requires": [ { "item": "Cloud Leap" } ] },
    { "from": "ED (Sanctum) - East Rooftop", "to": "ED (Sanctum) - Outside Nobility Hall", "requires": [] }, # fall
    { "from": "ED (Sanctum) - Outside Nobility Hall", "to": "ED (Sanctum) - East Rooftop", "requires": [
        { "item": "Cloud Leap" }, { "item": "Ledge Grab" }
    ] },
    { "from": "ED (Sanctum) - Outside Nobility Hall", "to": "ED (Sanctum) - Below Nobility Hall", "requires": [ { "item": "Super Mutant Buster" } ] },
    { "from": "ED (Sanctum) - Outside Nobility Hall", "to": "ED (Sanctum) - Root Node", "requires": [] }, # shortcut rope
    { # this is just a shortcut that doesn't matter in practice
        "from": "ED (Sanctum) - Outside Nobility Hall", "to": "ED (Sanctum) - Monitoring Panel",
        "requires": [
            { "anyOf": [
                [
                    { "item": "Mystic Nymph: Scout Mode" },
                    { "anyOf": [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" }, { "item": "Air Dash" } ] }
                ],
                # or we can bypass the shortcut door by going around the long way
                # this is doable on vanilla logic but is most likely only ever relevant on ls logic
                [ { "item": "Ledge Grab" }, { "item": "Cloud Leap" } ]
            ] }
        ],
        "medium_requires": [
            { "item": "Mystic Nymph: Scout Mode" }] # nymph to open the shortcut door, then t-dash over the water
    },
    { "from": "ED (Sanctum) - Below Nobility Hall", "to": "ED (Sanctum) - Root Node", "requires": [ { "item": "Super Mutant Buster" } ] },
    { "from": "ED (Sanctum) - Below Nobility Hall", "to": "ED (Sanctum) - Below Root Node", "requires": [
        { "item": "Super Mutant Buster" },
        { "item": "Mystic Nymph: Scout Mode" }
    ] },
    { "from": "ED (Sanctum) - Below Root Node", "to": "ED (Sanctum) - Ground Floor Below Root Node", "requires": [] }, # fall
    { "from": "ED (Sanctum) - Ground Floor Below Root Node", "to": "ED (Sanctum) - Below Root Node", "requires": [ { "item": "Grapple" } ] },
    { "from": "ED (Sanctum) - Ground Floor Below Root Node", "to": "ED (Sanctum) - Right Exit", "requires": [] }, # one-way door
    { "from": "ED (Sanctum) - Ground Floor Below Root Node", "to": "ED (Sanctum) - Elevator", "requires": [ { "item": "Super Mutant Buster" } ] },

    { "from": "ED (Sanctum) - Elevator", "to": "TRC - Upper Exit", "requires": [ { "item": "Elevator Access Token" } ] },

    # Nobility Hall
    # No root node in here, so no need for a 2nd region.
    { "from": "ED (Sanctum) - Outside Nobility Hall", "to": "Nobility Hall - Before Fengs", "requires": [], "portal_name": "EDS_BOSS_PORTAL" },
    { "from": "Nobility Hall - Before Fengs", "to": "ED (Sanctum) - Outside Nobility Hall", "requires": [], "portal_name": "NH_PORTAL" },
    { "from": "Nobility Hall - Before Fengs", "to": "Nobility Hall - After Fengs", "requires": [] }, # TODO: combat logic?

    # Tiandao Research Center
    { "from": "TRC - Upper Exit", "to": "TRC - Root Node", "requires": [] }, # one-way door
    { "from": "TRC - Root Node", "to": "TRC - Lower Mutant Spike Room", "requires": [
        { "item": "Super Mutant Buster" },
        { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] }
    ] }, # you could T-dash using the flying enemy, but it tends to knock you off the rope, and then you need
    # CL OR AD to reliably get back on the rope, so I'd rather leave this out of logic
    { "from": "TRC - Lower Mutant Spike Room", "to": "TRC - Lower Right Stairwell", "requires": [
        { "item": "Super Mutant Buster" } # one-way mutant barrier
    ] },
    {
        "from": "TRC - Ground Floor & Exits", "to": "TRC - Lower Sickbay",
        "requires": [
            { "item": "Super Mutant Buster" },
            { "item": "Grapple" },
            { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] }
        ],
        "medium_requires": [
            { "item": "Super Mutant Buster" },
            { "item": "Grapple" }
        ], # and T-dash
        "ls_requires": [
            { "item": "Ledge Grab" }, # setup LS on a ledge down several flights of stairs
            { "item": "Cloud Leap" } # then triple jump from Ground Floor Bookshelf to the mutant node platform above
        ]
    },
    {
        "from": "TRC - Lower Sickbay", "to": "TRC - Upper Levels",
        "requires": [{ "item": "Wall Climb" }],
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }] # triple jump past the broken stairs
    },
    {
        "from": "TRC - Lower Sickbay", "to": "TRC - Chest Above Sol Statue",
        "requires": [ { "item": "Cloud Leap" } ],
        "ls_requires": [ # T-dash setup, hover under the chest, LS vault
            { "item": "Ledge Grab" }, { "item": "Trick - Bow Hover" }
        ]
    },
    { "from": "TRC - Upper Levels", "to": "TRC - Chest Above Sol Statue", "medium_requires": [
        { "item": "Air Dash" } # and T-dash. Probably T-dash first since you need to slash the spikes before landing.
    ] },
    {
        "from": "TRC - Upper Levels", "to": "TRC - Xingtian Sickbay",
        "requires": [ { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] } ],
        "medium_requires": []
    }, # also a precise single jump I'd rather leave out of logic
    { "from": "TRC - Upper Levels", "to": "TRC - Root Node", "requires": [] }, # one-way door
    { "from": "TRC - Upper Levels", "to": "TRC - Mutant Barrier Platform", "requires": [] }, # fall
    { "from": "TRC - Upper Levels", "to": "TRC - Lower Right Stairwell", "requires": [] }, # fall
    {
        "from": "TRC - Mutant Barrier Platform", "to": "TRC - Upper Levels",
        "ls_requires": [{ "item": "Ledge Grab" }, { "item": "Cloud Leap" }, { "item": "Air Dash" }]
    },
    { "from": "TRC - Lower Right Stairwell", "to": "TRC - Mutant Barrier Platform", "requires": [
        [ { "item": "Cloud Leap" }, { "item": "Ledge Grab" } ]
    ] },
    { "from": "TRC - Lower Right Stairwell", "to": "TRC - Ground Floor & Exits", "requires": [] }, # fall
    {
        "from": "TRC - Lower Sickbay", "to": "TRC - Left Elevator Tendril",
        "requires": [ { "anyOf": [ { "item": "Cloud Leap" }, { "item": "Air Dash" } ] } ],
        "medium_requires": [] # T-dash
    },
    { "from": "TRC - Ground Floor & Exits", "to": "TRC - Dusk Guardian HQ Upper Levels", "requires": [
        { "item": "Super Mutant Buster" },
        # left node
        { "region": "TRC - Left Elevator Tendril" },
        # center node
        { "region": "TRC - Upper Levels" }, # from root node level, jump left to the platform above this node
        # right node
        { "region": "TRC - Lower Right Stairwell" }
    ] },
#    {
#        "from": "TRC - Dusk Guardian HQ Upper Levels", "to": "TRC - Dusk Guardian HQ Lower Levels",
#        "requires": [
#            { "anyOf": [
#                { "item": "Cloud Leap" },
#                [ { "item": "Air Dash" }, { "item": "Ledge Grab" } ]
#            ] }
#        ],
#        "medium_requires": [] # T-dash
#    }
    # this connection doesn't matter unless we add TRI to logic someday

    # Tianhuo Research Institute
    # nothing for now

    # Root Node Items
    { "from": "FSP - Root Node", "to": "OW - Root Node & Middle Exits", "requires": [
        { "item": "Outer Warehouse Root Node" }
    ] },
    { "from": "FSP - Root Node", "to": "Factory (GH) - Lower Levels & Root Node", "requires": [
        { "item": "Factory (Great Hall) Root Node" }
    ] },
    { "from": "FSP - Root Node", "to": "AF (Depths) - Root Node", "requires": [
        { "item": "Apeman Facility (Depths) Root Node" }
    ] },
    { "from": "FSP - Root Node", "to": "PR (East) - Root Node", "requires": [
        { "item": "Power Reservoir (East) Root Node" }
    ] },
    { "from": "FSP - Root Node", "to": "Radiant Pagoda - Root Node", "requires": [
        { "item": "Radiant Pagoda Root Node" }
    ] },
    { "from": "FSP - Root Node", "to": "LYR - Root Node", "requires": [
        { "item": "Lake Yaochi Ruins Root Node" }
    ] },
    { "from": "FSP - Root Node", "to": "GoS (East) - Root Node", "requires": [
        { "item": "Grotto of Scriptures (East) Root Node" }
    ] },

    # we don't have a good way of expressing "any 2 of these 3 regions"
    {
        "from": "FSP - Root Node", "to": "Left-Side Map Access",
        "requires": [{"anyOf": [
            [{"region": "Factory (MR) - Root Node"}, {"region": "Factory (PA) - Root Node"}],
            [{"region": "Factory (MR) - Root Node"}, {"region": "IW - Root Node"}],
            [{"region": "Factory (PA) - Root Node"}, {"region": "IW - Root Node"}]
        ]}]
    },
    {
        "from": "FSP - Root Node", "to": "Central Map Access",
        "requires": [{"anyOf": [
            [{"region": "AF (Depths) - Root Node"}, {"region": "CTH - Root Node"}],
            [{"region": "AF (Depths) - Root Node"}, {"region": "PR (Central) - Root Node"}],
            [{"region": "CTH - Root Node"}, {"region": "PR (Central) - Root Node"}]
        ]}]
    },
    {
        "from": "FSP - Root Node", "to": "Right-Side Map Access",
        "requires": [{"anyOf": [
            [{"region": "ED (Passages) - Root Node"}, {"region": "GoS (East) - Root Node"}],
            [{"region": "ED (Passages) - Root Node"}, {"region": "W&OS - Root Node"}],
            [{"region": "GoS (East) - Root Node"}, {"region": "W&OS - Root Node"}]
        ]}]
    },

    # Shop logic
    {
        "from": "FSP - Root Node", "to": "FSP Shops & Skill Tree (Low Cost)",
        "requires": [ { "anyOf": [
            { "region": "Left-Side Map Access" },
            { "region": "Central Map Access" },
            { "region": "Right-Side Map Access" }
        ] } ]
    },
    {
        "from": "FSP - Root Node", "to": "FSP Shops & Skill Tree (Medium Cost)",
        # we don't have a good way of expressing "any 2 of these 3 regions"
        "requires": [ { "anyOf": [
            [ { "region": "Left-Side Map Access" }, { "region": "Right-Side Map Access" } ],
            [ { "region": "Left-Side Map Access" }, { "region": "Central Map Access" } ],
            [ { "region": "Right-Side Map Access" }, { "region": "Central Map Access" } ]
        ] } ]
    },
    {
        "from": "FSP - Root Node", "to": "FSP Shops & Skill Tree (High Cost)",
        "requires": [
            { "region": "Left-Side Map Access" },
            { "region": "Central Map Access" },
            { "region": "Right-Side Map Access" }
        ]
    },

    {"from": "FSP - Root Node", "to": "FSP - Kuafu's Shop (No Cost)", "requires": [{"item": "Event - Kuafu in FSP"}]},
    {
        "from": "FSP Shops & Skill Tree (Low Cost)", "to": "FSP - Kuafu's Shop (Low Cost)",
        "requires": [ { "item": "Event - Kuafu in FSP" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Medium Cost)", "to": "FSP - Kuafu's Shop (Medium Cost)",
        "requires": [ { "item": "Event - Kuafu in FSP" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (High Cost)", "to": "FSP - Kuafu's Shop (High Cost)",
        "requires": [ { "item": "Event - Kuafu in FSP" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Low Cost)", "to": "FSP - Chiyou's Shop",
        "requires": [ { "item": "Event - Chiyou in FSP" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Medium Cost)", "to": "FSP - Chiyou's Shop (Medium Cost)",
        "requires": [ { "item": "Event - Chiyou in FSP" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (High Cost)", "to": "FSP - Chiyou's Shop (High Cost)",
        "requires": [ { "item": "Event - Chiyou in FSP" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Low Cost)", "to": "FSP - Kuafu's Extra Inventory (Low Cost)",
        "requires": [{"item": "Event - Kuafu Extra Shop Inventory"}]
    },
    {
        "from": "FSP Shops & Skill Tree (Medium Cost)", "to": "FSP - Kuafu's Extra Inventory (Medium Cost)",
        "requires": [{"item": "Event - Kuafu Extra Shop Inventory"}]
    },
    {
        "from": "FSP Shops & Skill Tree (High Cost)", "to": "FSP - Kuafu's Extra Inventory (High Cost)",
        "requires": [{"item": "Event - Kuafu Extra Shop Inventory"}]
    },

    # Skill tree logic
    {
        "from": "FSP Shops & Skill Tree (Low Cost)", "to": "Skill Tree After Tai-Chi Kick (Low Cost)",
        "requires": [ { "item": "Tai-Chi Kick" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Medium Cost)", "to": "Skill Tree After Tai-Chi Kick (Medium Cost)",
        "requires": [ { "item": "Tai-Chi Kick" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (High Cost)", "to": "Skill Tree After Tai-Chi Kick (High Cost)",
        "requires": [ { "item": "Tai-Chi Kick" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Low Cost)", "to": "Skill Tree After Unbounded Counter (Low Cost)",
        "requires": [ { "item": "Unbounded Counter" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (Medium Cost)", "to": "Skill Tree After Unbounded Counter (Medium Cost)",
        "requires": [ { "item": "Unbounded Counter" } ]
    },
    {
        "from": "FSP Shops & Skill Tree (High Cost)", "to": "Skill Tree After Unbounded Counter (High Cost)",
        "requires": [ { "item": "Unbounded Counter" } ]
    }
]
