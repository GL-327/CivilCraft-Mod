"""The parts a doorway is rebuilt with that the tunnel wreckage does not give, the desk and the lab finder (items/content/LabKit)."""

from flat import icon, ramp

ramp('ring_glow', 'E8FFFF', '8FE8FF', '40A8D8', '1A5A80')
ramp('desk_screen', 'D8FFFF', '7FE0F0', '2A8AA8', '103848')

icon('ring_segment', 'WLMD=copper b=iron:1 g=ring_glow:1', [
    '................',
    '................',
    '.........WWLLM..',
    '......WWLLLLLMD.',
    '....WWLLbLLLMMD.',
    '...WLLLLLMMDDg..',
    '..WLLbLMMDDgg...',
    '..LLLLMDDg......',
    '.WLLLMDg........',
    '.LLbMDg.........',
    '.LLLMDg.........',
    '.LLMDg..........',
    '.LLMDg..........',
    '.MMDD...........',
    '................',
    '................',
], outline=True)

icon('ring_cable', 'WLMD=iron kK=coal:2 c=copper:1', [
    '................',
    '....WWWWWWWW....',
    '....WLLLLLLM....',
    '.....kkkkkk.....',
    '.....kKkKkK.....',
    '.....KkKkKk.....',
    '.....kKkKkK.....',
    '.....KkKkKk.....',
    '.....kKkKkK.....',
    '....WLLLLLLM....',
    '....MMMMMMMD....',
    '...........kk...',
    '............kk..',
    '.............kc.',
    '................',
    '................',
], outline=True)

icon('ring_generator', 'WLMD=gunmetal r=copper:1 gG=ring_glow:1 R=wax:1 hH=hazard:1', [
    '................',
    '.......rr.......',
    '.......rr.......',
    '...WWWWLLWWWW...',
    '...WLLLLLLLLM...',
    '...WLggGGggLM...',
    '...WLgGRRGgLM...',
    '...WLgGRRGgLM...',
    '...WLggGGggLM...',
    '...WLLLLLLLLM...',
    '...WLhHhHhHLM...',
    '...WLHhHhHhLM...',
    '...MMMMMMMMMD...',
    '...DD......DD...',
    '................',
    '................',
], outline=True)

icon('computer_desk', 'WLMD=stone O=coal:3 sS=desk_screen:1', [
    '................',
    '...OOOOOOOOOO...',
    '...OssssssssO...',
    '...OsSssSssSO...',
    '...OssssssssO...',
    '...OsSssSssSO...',
    '...OOOOOOOOOO...',
    '.......OO.......',
    '..WWWWWWWWWWWW..',
    '..LLLLLLLLLLLM..',
    '..MD........MD..',
    '..MD........MD..',
    '..MD........MD..',
    '..DD........DD..',
    '................',
    '................',
], outline=True)

icon('lab_finder', 'cC=copper:1 WgG=glass:0', [
    '................',
    '.......cc.......',
    '.....ccCCcc.....',
    '....cgggggGc....',
    '...cggWWgggGc...',
    '...cgWWggggGc...',
    '..cCgggggggGCc..',
    '..cCgggggggGCc..',
    '...cgggggggGc...',
    '...cGgggggGGc...',
    '....cGGGGGGc....',
    '.....ccCCcc.....',
    '.......cc.......',
    '................',
    '................',
    '................',
], outline=True)
