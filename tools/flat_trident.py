"""The three tines of Poseidon's Trident (TridentGear.java). One is green through and through, one was struck while it was hot
and one belongs to a harbour nobody has seen."""

from flat import icon, ramp

ramp('td_salt', 'D2F6E0', '7FD0B0', '46A088', '2A6E66', '123A3E')
ramp('td_crust', 'FFFFFF', 'DCE4DC', 'A4B0AC', '5E6C70')
ramp('td_storm', 'FFE6B8', 'E8A860', 'B0703A', '74421F', '34190E')
ramp('td_hot', 'FFFFFF', 'D8F2FF', '8CCBFF', '4A7AD8')
ramp('td_far', 'E8DAFF', 'AE96E6', '7A60BC', '4C3A86', '221A48')
ramp('td_hole', '8CF0E8', '1C1030')

# A long leaf with one barb, the socket full of barnacles.
icon('salt_tine', 'WLMDO=td_salt cC=td_crust:1 w=td_crust:0', [
    '................',
    '.............W..',
    '............WL..',
    '...........WLM..',
    '..........WLMD..',
    '.........WLMD...',
    '...L....WLMD....',
    '...LM..WLMD.....',
    '....MMWLMD......',
    '.....WLMD.......',
    '....WLMDDM......',
    '...LLMD..DM.....',
    '..wLMDc.........',
    '..cCMwC.........',
    '...Cc...........',
    '................',
], outline=True)

# Bent like the bolt that hit it, with the light still in the crack.
icon('storm_tine', 'WLMDO=td_storm abc=td_hot:0', [
    '................',
    '............WL..',
    '...........WLM..',
    '..........WLaD..',
    '.........WLab...',
    '........WLbD....',
    '........LMaMD...',
    '.........MbaMD..',
    '..........WabD..',
    '.........WLcD...',
    '........WLbD....',
    '...ML..WLaD.....',
    '....MLWLbD......',
    '.....WLMD.......',
    '....DMDD........',
    '................',
], outline=True)

# Two halves that do not meet. What is between them is not a gap.
icon('far_tine', 'WLMDO=td_far g=td_hole:0', [
    '................',
    '.............W..',
    '............WL..',
    '...........WLM..',
    '..........WLMD..',
    '.....W...WLMD...',
    '.....LM..LMD....',
    '......MM.MD.....',
    '................',
    '.....g.g........',
    '....WL..D.......',
    '...WLMDDMM......',
    '..WLMD...MM.....',
    '..LMD.....D.....',
    '..MD............',
    '................',
], outline=True)
