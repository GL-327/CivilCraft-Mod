"""Crafting materials of the workshop batch (WorkshopGear): tar pitch, bellows leather, a vent coil, hive wax and a lode core."""

from flat import icon, ramp

ramp('tar', '9A9AB4', '5A5A72', '30303E', '1A1A24', '08080C')
ramp('fold', 'E8B87E', 'C08A52', '94643A', '5E3C20', '2E1A0C')
ramp('windings', 'FFD0A0', 'F08A4C', 'C0562E', '82301C', '40160C')
ramp('comb', 'FFF0A8', 'FCD04A', 'E0A01C', 'A8680E', '582E08')
ramp('lodeiron', 'E4E8F4', 'A0A8C4', '646C8C', '3E4560', '1A1E2C')
ramp('lodespark', 'F4FFFF', '8ADCFF', '3A9CF0')

icon('tar_pitch', 'WLMD=tar', [
    '................',
    '................',
    '......LLLL......',
    '....LLWWLMMM....',
    '...LWWLLMMMMM...',
    '..LWLLMMMMMMMD..',
    '..LLMMMMMMMMMD..',
    '.LMMMMMMMMMMMMD.',
    '.MMMMMMMMMMMMDD.',
    '.MMMMMMMMMMMDDD.',
    '..MMMMMMMMDDDD..',
    '..DMMMMDDDDDD...',
    '...DDDDDDDDD.D..',
    '....DDDDDD..DD..',
    '.............D..',
    '................',
])

icon('bellows_leather', 'WLMD=fold k=D8C080', [
    '................',
    '..WWWWWWWWWWWW..',
    '.WLLLLLLLLLLLLM.',
    '.LMMMMMMMMMMMMD.',
    '.DDDDDDDDDDDDDD.',
    '.WLLLLLLLLLLLLM.',
    '.LMMMMMMMMMMMMD.',
    '.DDDDDDDDDDDDDD.',
    '.WLLLLLLLLLLLLM.',
    '.LMMMMMMMMMMMMD.',
    '.DDDDDDDDDDDDDD.',
    '.WLLLLLLLLLLLLM.',
    '.LMkMMMMMMMMkMD.',
    '..DDDDDDDDDDDD..',
    '................',
    '................',
])

icon('vent_coil', 'WLMD=windings Gg=steel Ee=ember', [
    '................',
    '....GGGGGGGG....',
    '....GggggggD....',
    '..WWWWWWWWWWWW..',
    '.WLLLLLLLLLLLLD.',
    '.DMMMMMMMMMMMMD.',
    '..GGGGGGGGGGGG..',
    '..GggggEEggggD..',
    '..WWWWWWWWWWWW..',
    '.WLLLLLLLLLLLLD.',
    '.DMMMMMMMMMMMMD.',
    '..GGGGGGGGGGGG..',
    '..GgggggggggggD.',
    '....DDDDDDDD....',
    '................',
    '................',
])

icon('hive_wax', 'WLMD=comb Cc=comb:2', [
    '................',
    '................',
    '....WWWWWWWW....',
    '...WLLLLLLLLM...',
    '..WLLCLLCLLLLD..',
    '..WLCcCLCcLLMD..',
    '..LLLCLLLCLLMD..',
    '..LLLLLLLLLMMD..',
    '..LMMCMMMCMMMD..',
    '..LMCcCMCcCMMD..',
    '..LMMCMMMCMMDD..',
    '..MMMMMMMMMDDD..',
    '...MMMMMMMDDD...',
    '....DDDDDDDD.D..',
    '.............D..',
    '................',
])

icon('lode_core', 'WLMD=lodeiron Ss=lodespark', [
    '................',
    '................',
    '.......WW.......',
    '.....WWLLLM.....',
    '....WLLLMMMMD...',
    '...WLLMSMMMMMD..',
    '..WLLMMMSsMMMMD.',
    '..LLMMMMMMMMMMD.',
    '..LMMMMMMsMMMDD.',
    '..LMMMMMMMMMDDD.',
    '...MMMMMMMMDDD..',
    '....DMMMMDDDD...',
    '.....DDDDDDD....',
    '......DDDD......',
    '................',
    '................',
])
