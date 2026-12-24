"""Pets made at the Runic Altar (PetKennel.java) and the copy fragment. Every pet is drawn as the animal it is, in two colour ramps
of its own: W L M D is the body from light to dark, A a the accent, k an eye or a claw and w the white of an eye."""

from flat import icon, ramp

ramp('shard_rose', 'FFF0FF', 'E8C4FF', 'B47AF0', '7A3EB8', '3A1A66')


def pet(name, body, accent, art):
    """Lays the drawing in the middle of the icon, standing near its foot. Clear pixels at the end of a row are left out."""
    rows = art.strip('\n').split('\n')
    wide = max(len(row) for row in rows)
    left = (16 - wide) // 2
    rows = ['.' * left + row + '.' * (16 - left - len(row)) for row in rows]
    under = 1 if len(rows) < 15 else 0
    rows = ['.' * 16] * (16 - under - len(rows)) + rows + ['.' * 16] * under
    icon(name, 'WLMD=%s Aa=%s:1 k=1A1626 w=F6F2EA' % (body, accent), rows, outline=True)


pet('pet_tick_mouse', 'brass', 'iron', '''
....MM
...MLLM
...MLAM.MMM
.LLLLLMLLLLM
LLkLLLLLLLLLM
ALLLLLLLLLLLM.a
.WWLLLLLLLMMM.a
..WWWWLLLMMMDa
...A.A..A.A.a
.........aaa
''')

pet('pet_hourglass_beetle', 'wheat', 'obsidian', '''
...a......a
....a....a
.....DDDD
....DLLLLD
.a.DDDDDDDD.a
..aLWLMMLLMa
...LWAAAAMMD
.aaLLMAAMMMDaa
...LLMMAMMMD
...LLMAAMMMD
..aLWAAAAMMDa
.a..LLMMMMD..a
.....MMDDD
''')

pet('pet_bellwether_lamb', 'paper', 'gold', '''
...WW.WWWW.WW
..WWWWWWWWWWWL
.DDWWWWWWWWWLL
DMMMWLWWWLWWLLL
DkMMWWWLWWWLLLM
DMMMWWWWWLWWLLM
.DDAWLWWWWWLLM
..AAaWWLWWLLM
..AaaLLLLLLM
...a.D.D.D.D
.....D.D.D.D
''')

pet('pet_pendulum_bat', 'ink', 'amethyst', '''
....D......D
....MD....DM
D...MLMMMMLM...D
MD..LLLLLLLL..DM
MMDDLkLLLLkLDDMM
MMMMLLLWWLLLMMMM
DMMMLLWkkWLLMMMD
.DaMMLLLLLLMMaD
.D.aMMLLLLMMa.D
......MMMM
.......A
.......A
......aAa
......AAA
''')

pet('pet_sundial_cat', 'gold', 'copper', '''
..M...M
..MLMLM.....A
..LLLLL....AA
..kLLkL....A
..LLAAL....LA
...LWWL.....L
...LLLLLM...L
...LLLLLLM..L
...LWLLLLLM.M
...LWLLLLLMMM
...LWLLLLLMM
...LLLMLLLM
..AALAALLMMD
''')

pet('pet_metronome_heron', 'steel', 'ember', '''
...MMM
AALkLLMa
.A.LLM.aa
....LL
....LM
....LL
.....LLMMMM
.....LLLLLMMD
.....WLLLLLMMDD
......WWLLLMDD
.......WWMMD
........A.A
........A.A
.......AA.AA
''')

pet('pet_orrery_moth', 'amethyst', 'glow_gold', '''
....a......a
.....a....a
MMM...LWWL...MMM
LLLMM.LWWL.MMLLL
LAALLMLLLLMLLAAL
LAaALLLWWLLLAaAL
MLAALLLMMLLLAALM
.MLLLLLWWLLLLLM
..MMLLMLLMLLMM
..MLALMWWMLALM
..MLLMMLLMMLLM
...MM..WW..MM
.......MM
''')

pet('pet_shroud_hound', 'rot', 'bone', '''
....MM
...MLLM
.LLLLLLM
LLkLLLLM
kLLLLLLMM
.AALLLLLMMM
...LLLLLLLMMM
...WLLLLLLLMMD
...WLLLLLLLLMMA
...LLLMLLLLLMMA
...LLM.LLLLMMD
...LL..LLMLLM
..ALL.ALLAALL
''')

pet('pet_silkstep_jumper', 'coal', 'redstone', '''
.D..........D
D.D........D.D
D..D.MLLM.D..D
D..DMLLLLMD..D
.D.MLLLLLLM.D
..DLAALLAALD
.DMLAwLLAwLMD
D.MLAALLAALM.D
D..LkLLLLkL..D
.D.MMLLLLMM.D
..D.MAAAAM.D
.D...AaaA...D
D............D
''')

pet('pet_rattle_magpie', 'ink', 'bone', '''
...MMM
.aLkMMM
a..MMMMM
...MMMMMM
...AAMMAAM
...AAAAAAMM
...AAAALMMMM
....AAALLMMMM
.....AA.LLMMMD
.....k.k..MMDD
.....k.k...MDD
....kk.kk...DD
''')

pet('pet_gelatin_frog', 'slime', 'leaf', '''
..LLL....LLL
.LLkLL..LLkLL
.LkkLLLLLLkkM
.LLLLLLLLLLLM
LLLWLLLLLLLLMM
LAAAAAAAAAAAAM
LLLLLLLLLLLLMM
.WWWWWWWWLLMM
MLWWWWWWWWLLMM
MMLLWWWWLLMMMD
.MMD.LLLL.DMM
MMMD......DMMM
''')

pet('pet_veilstep_fox', 'obsidian', 'ender', '''
..D...D
..MD.DM
..LLLLLM
..AkLLkM
.WWLLLLM...MM
..kWWWLM..MLLM
...WWLLMM.LLLM
...WWLLLMMLLLM
...WWLLLLMLLAM
...WLLLLLMLAAM
...WLLLLLMAAA
..DDLLDDLMAA
..DD..DDDD
''')

pet('pet_tithe_boar', 'copper', 'gold', '''
........DDDD
..D..DDDLLLMD
..MLLLLLLLLLMD
.LLkLLLLLLLLMM
LLLLLLLWLLLLMMa
kkLLLLLLLLLLMMa
.AALLLLLLLLLMM
.A.WWLLLLLLMMD
....LLLLLLMMMD
....MM.MM.DD.DD
....MM.MM.DD.DD
''')

pet('pet_hush_axolotl', 'salmon', 'wax', '''
A..............A
.A............A
AAa.LLLLLLLL.aAA
..AaLLLLLLLLaA
AAaLLLLLLLLLLaAA
..aLkkLLLLkkLa
AAaLkwLLLLkwLaAA
...LLLLLLLLLL
...WLLkkkkLLW
....WWLLLLWW
.....LLLLLL
....LLLLLLLM
...LL.LLLM.LL
.......LLM
''')

pet('pet_bramble_fawn', 'leather', 'oak_wood', '''
.A..A
.AA.A
..AAA
.MLLM
.LkLLM
kLLLLM
..WLLLM
...LLLLMMMMMM
...LLLWLLWLLLMW
...LLLLLWLLWLMW
...WWLLLLLLLMM
....LLM...LLM
....LL....LL
....kk....kk
''')

pet('pet_mourner_crow', 'coal', 'obsidian', '''
....MMMM
..ALWkMMM
AAALLLMMMM
.A..LLMMMMM
....LLLMMMMM
....LMLLMMMMM
....LMMLLMMMMD
.....LMMLLMMDD
......LLLMMDD
.......A.A.DDD
.......A.A..DD
......AA.AA
''')

pet('pet_tidepool_crab', 'redstone', 'copper', '''
.LL........LL
LLML......LMLL
L.ML......LM.L
..MLw.ww.wLM
...MLk..kLM
..LLLLLLLLLL
.LLWLLLLLLLLM
LLLLLLLLLLLLMM
MLLAAAAAAAALMM
.MMLLLLLLLLMM
.M.MMMMMMMM.M
M..M.M..M.M..M
''')

pet('pet_ashwing_imp', 'ember', 'coal', '''
.A..........A
.AA.LLLLLL.AA
..ALLLLLLLLA
...LkWLLkWL
a..LLLLLLLL..a
aa..LkkkkL..aa
aaa..LLLL..aaa
aaaaLLLLLLaaaa
.aaLLWWWWLLaa
.a.L.WWWW.L.a
....LLLLLLL
....LL..LL.LL
....MM..MM..AA
''')

pet('pet_parley_parrot', 'emerald', 'redstone', '''
....LLLL
...LLLLLLM
..AkwkLLLM
.AA.wwLLLM
.aA.LLLLMMM
..a.LLLLLMMA
....LLLLMMAAA
....LLLLMMAAa
.....LLLLMAAa
......LLLMMaa
......k.kLLM
...DDDDDDDDMD
.........LLM
..........LM
''')

pet('pet_plated_ant', 'oak_bark', 'iron', '''
...a......a
....a....a
....MLLLLM
....kLLLLk
.....MLLM
.aa..DMMD..aa
...aaAAAAaa
.....AaaA
.aaaaAAAAaaaa
.....DMMD
..aaALLLLAaa
.a..LWLLMM..a
....LLLMMD
....AAaaaa
''')

pet('pet_mirror_terrier', 'iron', 'steel', '''
..M.M
..MLLM.......M
.LLLLLM.....LM
kLkLLLM.....L
WLLLLLLMMMMLL
WWWLLLLLLLLLM
.WWALLWLLLLLM
..W.ALLLLLLMM
...LLLLLLLLMM
...LLM...LLM
...LL....LL
..WWL...WWL
''')

pet('pet_left_hare', 'string', 'wax', '''
......MM.MM
......LM.LM
......LA.LA
......LA.LA
......LLLLM
.....LLkLLLM
....ALLLLLLM
.....WWLLLM
..MMMLLLLLM
.MLLLLLLLLM
MLLLLLLLLWM
MLLLMMLLLWM
WLLLLLMLLWM
WMMMLLLMLL
''')

pet('pet_seedpod_wren', 'leather', 'leaf', '''
..........MM
..MMM....MM
.MLkLM..MM
aLLLLLMMMA
.WLLLLLAAA
.WWLLLMAAAA
..WWWLLMAAM
...WWWLMMM
....WWWMM
.....a.a
....aa.aa
''')

pet('pet_salt_gull', 'glass', 'steel', '''
...WWW
.aWkWWW
aaWWWWW
...WWWWW
...WWWWWAA
...WWWWAAaaa
...WWWAAaaaaa
....WWWAAaaaak
.....WWWWAA.kk
......a.a
......a.a
.....aa.aa
''')

pet('pet_kiln_gecko', 'copper', 'wheat', '''
..LLL
.LkLLM
LLLLLM.A
.LLkLMLL
..LLLLLM
A.LLWLLM
.LLLLWLLM.A
...LLLWLLLL
....LLLWLLM
..A.LLLLLLM
...LLLLLLLLM
......MLLM.LLA
.......MLLM
......LLM
''')

pet('pet_cold_ember_fox', 'steel', 'glow_cyan', '''
.............AA
.D.D........AAA
.MLLM......LAAa
kLkLLM....LLLa
WWLLLLLLLLLLM
.WWLLLLLLLLLM
...WLLLLLLLLM
...WWLLLLLLMM
...LLD...LLD
..LL......LLD
..DD.......DD
''')

pet('pet_folio_skink', 'paper', 'ink', '''
.WWWW
WkWWWWL
WWWWWWLLL
.A.LAAWWLLL
..AWWLAAWWLLL
...A..WWLAAWLL
......A..WWLLL
.........A.LLM
..........LLM
........LLLM
.....LLLLM
...LLLMM
..LM
''')

pet('pet_sapwood_owlet', 'oak_wood', 'wheat', '''
...M........M
...MMMMMMMMMM
..LLLLLLLLLLLM
..LwwwLLLwwwLM
..LwkkwLwkkwLM
..LwkkwawkkwLM
..LLwwLaLwwLLM
..MLLLLLLLLLMM
.MMLALALALALMMM
.MMLLALALALLMMM
.MMLALALALALMMD
..MMLLALALLMMD
...MMLLLLLMMD
....aa...aa
''')

pet('pet_rustback_crab', 'salmon', 'stone', '''
.....AAAA
...AAAaaAAA
..AAaAAAAaAA
..AaAAAAAAaA
.AAAAaaAAAAAa
.AAaAAAAAaAAa
.aAAAAAAAAAaa
..kaaaaaaaak
.LwLLLLLLLLwL
LLLLWLLLLLLLLL
LM.MMLLLLMM.ML
LL..M.MM.M..LL
.L.M..M..M..L
''')

pet('pet_slack_gull', 'cod', 'steel', '''
k.............k
ak...........ka
aaa.........aaa
.AAaa.....aaAA
..LAAaa.aaAAL
...WLAAWAALW
....WWWWWWW
....aWkWkWa
.....WWWWW
......aaa
......WWW
.......W
''')

pet('pet_fleetfoot_hare', 'wheat', 'paper', '''
.....MMMMM
..MLLAAAM
.LLLLLMM
.LkLLLLM
ALLLLLLMMMMM
.WWWLLLLLLLLM
...WLLLLLLLLLMA
..LLWWLLLLLLMAA
LLL..WWLLLLLM
L.......MLLMM
..........MLLM
............MMM
''')

pet('pet_hearth_hedgehog', 'leather', 'ember', '''
......A.A.A
....A.AaAaAaA
...AaAaMaMaAaA
..AaMaMaMaMaMa
..LMaMaMaMaMaA
.LLLMaMaMaMaMa
LLkLLMaMaMaMaA
kLLLLLMaMaMaM
.WWLLLLMMMMMM
..WWWLLLLLLMM
...MM.MM.MM
''')

pet('pet_seam_badger', 'coal', 'iron', '''
.....MMMMMM
..AAMMMMMMMMD
.AAMAAMMMMMMMD
AAMMMAAMMMMMMMD
kMMkMMAAMMMMMMD
AAAMMMAAMMMMMMD
.AAAAAAMMMMMMMD
...DDDDDMMMMDDD
...DD.DD..DD.DD
..aaa.aa.aaa.aa
''')

pet('pet_fourleaf_rabbit', 'emerald', 'gold', '''
...LM....LM
...LA....AL
...LA....AL
...LLM..MLL
...LLLLLLLL
..LLkLLLLkLM
..LLLLaaLLLM
...WWLLLLWM
...LLLLLLLLM
..LLAA.AALLM
..LLAAaAAMLM
..LLLaAaLLLM
..LLAAaAALLM
...WWLaLWWM
''')

pet('pet_lectern_toad', 'leaf', 'ink', '''
.....LLL
...LLLkLL
..LLLLLLLMM
.WLLLLDLLLMM
WWkkkkLLLDLMM
.WWWLLLLLLLLMM
..WWLLDLLMLLMM
.WWWLLLLLLMMMD
MMWWWLLMLLLMMD
.MMwwwwwMLLLMM
.kwwAwAwkMMMM
.kwAwwAwk
''')

pet('pet_granary_vole', 'oak_wood', 'wheat', '''
...MM.......A
..MAAM.MMMMAA
..LLLLMLLLLaA
.LLkLLLLLLLLa
ALLLLLLLLLLLMM
.WWLLLLLLLLMMM
..WWWLLLLLMMMD
...WWWWLLMMMD
...A.A..A.A
''')

pet('pet_heartwood_squirrel', 'carrot', 'oak_bark', '''
..M.M....LLLL
..LLLM..LLLLLM
.LLkLM.LLLMMLLM
.LLLLM.LLMLLMLM
..WLLM.LLLLMLLM
..WLLLM.LLLLLM
.AWWLLLM.LLLLM
AaALLLLLM.LLLM
.AWWWLLLLLLLM
..WWWLLLLLLM
..WWLLMLLLM
...LLLLMLLM
..LLLL.LLLL
''')

pet('pet_kingfisher', 'diamond', 'carrot', '''
......L.L
.....LLLLL
....LLLLLLM
kkkkkLkLLLM
..kkkAALLLMM
....wwALLLMM
...AAAAALLMMM
...AAAAAALLMM
...AAAAAALMMMD
....AAAAaMMMD
.....Aaaa.MDD
......k.k..D
.....kk.kk
''')

icon('copy_fragment', 'WLMD=shard_rose Gg=glow_cyan', [
    '................',
    '.......WW.......',
    '......WLLM......',
    '.....WLLGLM.....',
    '.....WLGLMM.....',
    '....WLLGLMDM....',
    '....WLGgLMDD....',
    '...WLLGLMMMD....',
    '...LLGgLMMDD....',
    '...LLGLMMMDD....',
    '....LGLMMMD.....',
    '....LLMMMDD.....',
    '.....MMDDD......',
    '......MDD.......',
    '.......D........',
    '................',
], outline=True)
