# Writing a copy

How a copy is made. Two files each, and nothing else needs touching except one line in `AllCopies.every()`. The finished examples are `kinds/Twin.java` with `tools/copy_002.py`, and `kinds/LeftHand.java` with `tools/copy_003.py`. Read both pairs before writing one.

Every copy has to be fully unique. If a piece of land, a structure, a weapon's effect or a boss move could be lifted into another copy with the colours changed, it is not done.

## What each copy has

- Its own land, with three or more biomes of its own from copy 13 on. Copies 4 to 12 start from the original world's ground and break it.
- Two to four blocks of its own ground and four ores.
- One armour set with a silhouette no other set has, five weapons of different kinds, five tools (pickaxe, axe, shovel, hoe and rod), two charms, two foods, one odd item and the boss's part.
- Two or three creatures, one hunter and one boss with at least five moves and two phases.
- Three structures people find and one boss's place, with something to read that tells what happened there.

Names and the story of each copy are in `docs/LORE.md`. Where a copy sits, its letter and line, is in `AllCopies`.

## Letters and lines

A copy is a line (1 to 12) and a letter (A to F): label `B3`, world `copy_b3`. Lines 11 and 12 are the great copies. Their nodes open with their section and never hold the next one up, so they can be written in any order. The letter sets how strong everything in it is: creature level, gear strength, gear tier, warp and prices all come from the table in `Letter.java` and are the same for every copy of that letter. Nothing in a copy file sets them. The Bottom comes after the last letter of every line. A copy off the lines has a label with a point in it, such as `103.5` or the tutorial's `1.5`, borrows a letter's strength and is never next on a line.

The thirty copies that had numbers keep the number as the name of their files and their seed (`Copy.files()`, from the table in `Renames.java`), so their ground never changes. A new copy's files go by its label in lower case: biomes in `worldgen/biome/copies/a3/`, the art in `tools/copy_a3.py` with `Copy('a3')`.

## The Java file: `src/main/java/com/civilcraft/world/copies/kinds/<Name>.java`

A `public final class X extends Copy`. The constructor is one of:

- `super(Letter.A, 3, "Low Tide", 0xRRGGBB)` for a copy on a line. This one is A3.
- `super(Letter.BOTTOM, 0, "The Bottom", colour)` for the Bottom.
- `super("1.5", Letter.A, "The Leaflet", colour)` for a copy off the lines, with the letter whose strength it has.

It must answer `subject`, `arrival`, `biomes`, `rock`, `bossPlace`, `land`, `content` and `boss`. Optional: `subjectSite`, `thinPointSite`, `postSite`, `siteSpacing`, `floats` (structures may hang over nothing), `level` (snap a structure's height), `bossSink`, `breathe` (once a second for each person there), `biomePace`, `mirrored`, `originalStructures`.

### Subject, thin point and post

- `subject()` is one line of paperwork: the one thing the void got hold of when this copy was poured, written as the thing, such as `"one breath, contractor not named"`. `paperwork()` makes it `Copy C-10. Subject: one breath, contractor not named.` No full stop of your own.
- `subjectSite(CopySites sites)` is where the subject stands to be found. Standing within 20 blocks of it puts it on the player's file. The default is the copy's first kind of structure nearest a spot picked from the seed. Give the subject a structure of its own and return `placed.zone("subject")`, or any block.
- `thinPointSite(CopySites sites)` is the one place in the copy where the next copy on the line took its subject from. The default is open ground 320 to 440 blocks from the way in. When somebody who has not found it comes within 40 blocks it shows on the ground, and walking into it starts the wave fight that guards it. Held, it goes on the file of everyone who fought, and the desk can dial the next copy on the line. The chip reads `thin` within 128 blocks and `very thin` within 40. Put it somewhere that makes sense for what the next copy is made of.
- `postSite(CopySites sites)` is the camp MFLUX left. The default is one of the copy's structures near the way in, never the subject's. Return null for none.
- A copy that drew its own subject, thin point or post names them in `subjectPlace()`, `thinPointPlace()` and `postPlace()`. Each stands once: the subject about 260 blocks out the other way from the thin point, the post about 160 out, the thin point's on the default spot. The hooks then find the zones `subject`, `thin` and `post` in them. A small copy laid out by hand lists its structures with their spots in `stands()` and finds one again with `sites.standing(id)` (see `Leaflet`). A kind of structure from `site(...)` that is also in `stands()` keeps its name and its people there. With the weight 0 it stands nowhere else, always the way round it was drawn (see `FirstFlight`, where everything has to look into the wind).
- `CopySites` hands these hooks `arrival()`, `seed()`, `surface(x, z)`, `near(x, z, range)`, `bossPlaces()` and the defaults `plainSubject()`, `plainThinPoint()` and `plainPost()`. All three hooks must be pure functions of the seed.

A copy's research node asks for its subject found, its keeper beaten, its thin point found and its four ores brought back. Its recipes open with that node. A copy below another on its line opens at a desk for somebody who has found the thin point above it, has its letter's section researched and pays the price (`CopyAccess`).

### Land

- `Land` for a world of its own. `surface(x, z)` is the top solid block of open ground and `column(c)` lays it: both must be pure functions of position and seed, and they must agree, because structures stand on `surface`.
- `Echo` for copies made from the original's ground. `reshape(x, z, base)` says where the ground ends. `column(c)` starts as the original's column. `Echo.move` shifts the top of a column and keeps its skin. If the land does not need the original's own chunk, have `echo()` answer false, read heights with `smooth(x, z)` and dig with `caves(c, top, 0.11)`: that loads six times faster (see `LeftHand`). Never call `base` for every column.
- `Noise.at`, `layers`, `ridge`, `cell` (jittered points, for anything big that repeats), `step`, `mix`. Anything wider than 15 blocks goes in `column` as a function of the nearest `cell`. Never in `dress`.
- `dress(Dresser d)` is for what stands on the ground: `scatter(times, biome, spot)`, `tree`, `conifer`, `blob`, `beam`, `spike`, `arch`, `hang`, `patch`, `post`, `disc`. Nothing may reach more than 15 blocks past its chunk. A thing you put up without `scatter` goes into `d.whole(...)`, so that it stays away whole where it would run into a place. One that several chunks draw together asks `d.close(x, z, range)` first.
- `b("stone")`, `b("oak_log[axis=y]")` or `b("cc:my_block")` gives a block. Keep them in fields, never look one up per column.
- Use 26.4 block names. `chain` is `iron_chain` now. An unknown name in Java stops the copy from loading, and in a structure the whole structure is skipped with only a line in the log.
- Biomes are 100 to 300 blocks wide. Go to the trouble of making the ground dramatic: height range of 60 to 150 blocks, overhangs, arches, holes. Flat is a failure unless flat is the idea.
- Bedrock or something like it at the bottom unless the copy has no bottom.
- Speed matters. A chunk asks for 256 columns. Sample slow noise once a column and not once a block, and use a 3D field at most every fourth block.

### Set pieces

Anything bigger than a structure spec (they stop at about 63 blocks and are pasted whole) is a set piece in `world/copies/piece`. It is worked out one column at a time as the land is made, so a 1,150 block arena costs nothing until somebody walks up to it. The worked example is `piece/Colosseum.java`, the arena of B11. Read it before writing one.

- **Where it stands.** `SetPiece.spot(seed, salt, from, to)` picks a middle from the seed, `from` to `to` blocks out from the middle of the world. Build the piece once in the land's constructor and keep it in a field.
- **Hand it over.** The land answers `pieces()` with it and wraps its own height in `surface`: `return arena.surface(x, z, ownHeight(x, z))`. That is all. After `column` the piece is laid over every column it covers by itself, the ground under it is levelled to its `base` and blended back to the land's own over the `apron` (48 by default, never under 16), and ores, `dress`, the copy's structures, its boss's places and the way in all keep out of it.
- **Shapes.** `SetPiece.at(name, x, z, base)`, then `.add(shape)` for each, laid in order. A shape is where a column falls and a `Section` is what it is made of:
  - `new Ring(x, z, a, b, ia, ib)` is an oval band: tiers, a wall of arches, a ditch and bank, a stone circle. `Ring.whole(x, z, a, b)` is a whole oval: a floor, a round tower, a lake. `u` runs round it measured along the outside, `v` in from the outer edge, `width` across to the inner edge.
  - `new Strip(fromX, fromZ, toX, toZ, width)` is a long band at any angle: a road, a ramp, a colonnade, a rail, a hall. `Strip.hull(sternX, sternZ, bowX, bowZ, beam, bow, stern)` narrows to a bow and rounds a stern, for a liner or the elephants' road. `u` runs along it and `v` across from its left.
  - `new Rect(x, z, sizeX, sizeZ)` is a block of ground: a pyramid, terraces, a pit. `.cells(8, 8)` cuts it into a grid and every column knows its `cellX`, `cellZ` and where it is in the cell.
  - `.bays(80)` cuts a shape into that many bays of the same length, `.bay(41)` into bays that long. Every column then knows `bay`, `inBay`, `fromBayMiddle()` and `fromBayEnd()`, which is all one arch needs.
  - `.reaches(below, above)` says how far under and over its `base` it goes. The piece reports its own `bounds()` from these.
- **Sections.** A lambda `(c, at) -> ...` that sets blocks with `c.set` and `c.fill`, heights from `at.base`. It must depend on nothing but `at`. `Sections.steps(rise, run, most, body, top)` is a pyramid or terraces, `Sections.alongBays(spec, dy)` lays an ordinary spec from `structures/` in every bay, bent round a ring or along a strip (its x along the bay, its z inward), and `Sections.inCells(spec, dy, turn)` lays one in every cell of a grid, turned as you like. So one bay of arches, one bay of pigeonholes, one clay figure or one house front is drawn as a small spec with `c.build` and repeated as far as you want.
- **Named spots.** `.zone("subject", dx, dy, dz)`, `"thin"` and `"post"` are found by the copy's default hooks, so a piece can hold all three. Any other name is yours to read with `zone(name)`.
- **Things that move.** `.mover(Mover.grid(...))` or `Mover.at(...)`: the spots where something moves and what to show there, as a `Scene` of one to eight display blocks with tweens on `scene.every`. Once a second each person gets the six nearest spots within 64 blocks and a world shows 24 at most, so ten thousand heads that turn cost the same as six. Never spawn mobs for this.
- **Height.** A copy's world runs from y -64 to 319, and every piece must fit, which `CopyPrep` checks and logs. A copy with land of its own may ask for up to 512 high from y -64 (to y 447) with `c.world(..., height=448)` in its `tools/copy_*.py`; a test holds every world to that. A copy made from the original's ground keeps 384. A taller world makes every chunk a little slower to make, and Bedrock clients only know a world of y -64 to 319, so Bedrock players through Geyser will most likely not see anything above it. Check that on the Bedrock proxy before a copy relies on it.
- **Look at it.** `/cca piece colosseum` opens a world of its own with flat grass and only the piece on it, made as you walk, and stands you outside the apron. `/cca piece close` throws it away. Add a new piece to `PiecePreview.PIECES` to see it the same way.
- **Speed.** A chunk asks for 256 columns, each of which may run every section of every shape over it. Work out a column from sums, never by looking at blocks or other columns. The arena does one oval sum and a loop up its height for each column.

### Content

`Kit kit` registers everything and `Acts act = kit.acts()` has the verbs abilities are written in. Damage and stats are written once at middle-of-the-game strength (a sword is about 190 to 210 DAMAGE) and scale with the copy's letter by themselves.

- `kit.block(id, name, hardness, light, lore)`, `kit.ore(id, name, rank 0-3, minY, maxY, light, base, lore)` four times in rank order, `kit.part(...)`.
- `kit.armour(set, name, names, colour, toughness, lore, lean...).two(text, stats...).four(text, stats...).always(hook).on(piece, ability).winged().make()`. Armour is only ever crafted, from the copy's first three pure ores (more the deeper the copy, never the boss's part). No chest, drop or stand hands it out: stands in a copy's structures stand bare.
- `kit.gear(id, name, kind, best, lore, abilities, stats...)`: exactly one weapon has `best = true`. `kit.tool(kind, id, name, lore, abilityOrNull, extra...)`.
- `Kit.click`, `swing` (left click, for bows), `sneak`, `onHit`, `onKill`, `onHurt`.
- `kit.charm`, `kit.food`, `kit.odd`, `kit.creature(MobType, Look)`, `kit.loot(structure, drops...)`.
- `local(type, weight)`, `hunter(type)`, `site(spec, name, weight, guards...)`, `sunk(...)`.
- Creature health is written as a vanilla mob's (20 to 45). Each does one odd thing in `.every(period, mob -> ...)`.
- Sounds go by name: `Acts.sound(player, "block.bell.use", 1, 0.8)`.

An ability must do what its text says. Effects on enemies go through `Gear.enemies` or a helper that uses it, so nobody hits a teammate.

### Boss

Extend `CopyBoss`. `pct(28)` is 28% of the health of somebody in this copy's armour. `circles`, `lanes`, `round`, `everyone`, `call` and the ready shapes in `Moves` cover most moves, and at least two moves should be written out by hand because they are this boss's idea. Wind-ups are 1.0 to 2.0 seconds. `dress()` builds the body out of 12 to 25 blocks with `Body` on a hidden mob: give it a shape that reads from 20 blocks away.

## The Python file: `tools/copy_<files>.py`

`from copykit import *`, then `c = Copy('13')` for an old copy (B4) or `c = Copy('a3')` for a new one, in `tools/copy_a3.py`. Run `python tools/copykit.py --only B4 --sheet DIR` (a label or an old number) and look at every sheet. 103.5 is `Copy('103.5')` in `copy_103h.py` and 1.5 is `Copy('1.5')` in `copy_001h.py`.

- `c.world(...)` is the sky: colours, fog distances, a stopped sun, stars, particles, music. Make the light of the place part of what it is.
- `c.biome(name, ...)` for each name in `biomes()`, in any order.
- `c.ground(id, style, base, accent, second)` and `c.ore(id, colour, face, raw, pure, host)`. The styles and shapes are listed in `copykit.py`. No two ores in one copy share a face or a shape.
- `c.icon(id, colour, rows, **extras)` for the boss's part, drawn by hand. `c.food(id, shape, colour, a, b, c)`.
- `c.mat(name, kind, colour)` makes materials, named `c13_something`. Gear is made with the calls in `tools/models.py` (see `tools/README.md`). At least three of the five weapons are modelled by hand with `@model`. Coordinates stay between -16 and 32.
- `icons(set, ...)` for the armour in the pack and `@armor(set)` for it worn: hand placed pixels on every part. Chestplates with a cape or wings use `s.wing`, and then the Java needs `.winged()`.
- `@humanoid(name)` for creatures on zombie and skeleton bodies, with a head built in `s.kit`. `@shell` for anything else.
- `c.build(id, size, why, **blocks)` for structures. A floor is at y 0 and people stand at y 1. Vary every wall, put three layers of detail on it, furnish it, light it and make the outline good from outside. The boss's place is 41 to 63 across, has room to fight in and calls `lair((x, y, z) of the boss, (x, y, z) of the tunnel)`. It stands `bossRooms()` times (4 unless the copy says otherwise) round the arrival: the first 160 to 280 blocks out, the rest out to 400, each with the way down; the minimap points at the nearest until the boss is beaten. Structures use the copy's own blocks.
- Every chest, note and floor has to be reached on foot. `python tools/walk.py structures/<id>.json` walks through a structure and names what nobody can get to, and pits with no way out. It reads from the copy's class how deep a place is dug in. `WaysTest` does the same in the game for whole copies, with the land round each place as it is: set `CC_WAYS` to labels or `all` and run `gradlew runGameTest -Ponly=ways_test_*`. It also says where a place is not as it was drawn. A ring wall round a boss gets its gates with `ways(cx, cz, angles, inner, outer, frame, lamp)`. Anything forgotten later goes into the table in `tools/ways.py`.

## Slips that have happened

- `d.range(a, b)` counts `b` too. For a list it is `d.range(0, list.length - 1)`.
- `d.top(x, z)` is the top solid block. The first free one is the one over it.
- The game's height map sees only the blocks in `data/minecraft/tags/block/blocks_motion_no_leaves.json`. Where the top of the ground is a block of the copy's own and not in that list, ore, plants and creatures are put at the bottom of the world.
- Grass, bushes and saplings fall at the next change beside them unless their ground is in `supports_vegetation.json`. Bamboo has a list of its own.
- Two flights of stairs one over the other leave no room for a head if the upper one is boxed in. Paint a wall before its door is cut and not after.
- What `dress` puts on the ground reaches 15 blocks past its chunk, and the chunk next door may hold a place that stands already. A thing that would run into a room or onto a floor of a place is left out whole. Grass and flowers come up on its lawns. Nothing the game itself plants starts on a place, and its trees do not grow into the rooms (`Rooms`).
- A place that is dug in (`sunk(name, title, weight, sink, ...)`) has its yard on course `sink` of the drawing. That yard counts as standing on the ground, and so does everything from there down. What starts higher hangs, and the land is kept three blocks under it.
- A keeper's place is turned by chance when it is set down. A keeper never moves by a fixed offset from `centre()` along x or z. Ask the place itself, as the Crier does with `zone("tunnel")`.
- `floats` is for lands with nothing under a place. The ground is worked to meet the floor of a place everywhere else. A land of hills that only looks as if it floats gets doors that open into a slope, as Clicker did.
- A structure clears the columns it stands in. Water of a pond that reaches into it is left standing open on that side. `Land.stands` hands a land its structures before any ground is made, so `column` can leave such a pond dry. `surface` may not ask them. `PansByPlacesTest` looks for it.
- The generator writes over an older item's art without a word. Check an id against `models/item` and `structures` before the first run.
- `.winged()` without a painted `s.wing` stops every item in the mod from loading.
- An old void ore comes in with `DeepOre.take`. Give it heights when the copy's land is not where the ore lies at home.
- `Xf.aim` takes the shortest turn, and on a slope that rolls a thing over. It is for ropes and beams. Whatever has a top takes `Xf.heading`. No test without a client can see it, so work out which way is up in a unit test the way `HaulWayTest` does.
- A model shown with a scale below zero is seen from behind. A flat one needs its other side drawn as well or it is not there.
- The game gives somebody who died a new body on the old connection. What is sent to `player.connection` for the old one arrives in the world they came back to.
- Copies are visited in creative as well. Nothing a visitor should see may wait for survival.
- Something long that goes round a bend swings both its ends out over the edge. Work out once what room it takes on its whole way, cut the rock back to that and keep everything people have built out of it. `CrossingLane` does it for elephants forty four long and its test found fifteen hundred places nobody would have seen on a picture.
- `light[level=11]` hangs on nothing, so tidying a drawing takes it out again. It goes in after that, as `lit` in `tools/crossing_mason.py` does it.
- A place that is dug into the ground says how deep twice: `Build.level` in the drawing and the sink of its `Stand`.
- The game lights what an item display shows by the side of a block each face is nearest to in its model, turned the way the display is turned. `shade_direction_override` changes nothing about it. A sheet that stands up gets between a half and three quarters of the light, by where it looks, so sheets side by side show as a patchwork. One that lies back 60 degrees in its model counts as a top, and `CrossingFar.upright` stands it up again with all its light.
- What is drawn in place of land that is too far off is also wanted for land that has not come yet. Somebody who arrives has a few chunks round their feet and nothing where the great thing should be. `CrossingWallSight` asks for each sheet whether its chunks were sent, and `FarView.sent` asks the same for a direction.
- A test that looks at a great many columns lets them go again (`@AfterAll`). All the tests share two gigabytes and it is the next one that falls over.
- A structure is set down at the middle of 25 heights from `surface`, and some of those lie one block past its far edges. Under an overhang `surface` is the top of it, so a place that only touches one goes up into the air. Keep a few blocks clear.
- The block of an ore is `cc:<id>_ore`. A name that does not exist is an exception on a worker thread, and the server then waits for that chunk for ever without a word.
- A text in a boss file has at most 90 letters and its record 180. One line over that and no boss in the mod has a file.
- A test that walks a player by itself sends one position a tick and a `ServerboundClientTickEndPacket` after it, answers each teleport and ticks the connection. Otherwise the player is thrown out and every packet after that is lost (see `FlightOnServerTest`).
- A Bedrock player knows no gravity attribute and no added push, only `ClientboundSetEntityMotionPacket`, which replaces their whole speed. Told again every other tick out of what they were last heard to do, a small lift adds up and they fly off. Keep the speed they should have on the server, let it fall there as it would here and tell them that (`Gust.Flown`). On the ground such a packet takes the jump away that is just beginning. Try both games in the same test.
- Whoever goes faster than a block and a half a tick is put back by the game as soon as their line or the server is held up for a third of a second, because all of that way then comes in at once. `CarriedMixin` lets those off whom the gust of F12 carries. Pushes sent to somebody whose game is still drawing the land wait there and go off all at once, so `OneGust` says nothing until they have moved.

## Words

Everything a player reads follows these and there are no exceptions: no em dashes, no comma before "and" or "or" at the end of a list, no "it is not X, it is Y". Short plain sentences. Dry, a little sad, sometimes funny. Nothing explains the joke. Nobody in a note knows they are in a copy unless the plan says so.

Never use anything from a real game, film or brand.

## Checks before it is done

1. `python tools/copykit.py --only N --sheet DIR` runs clean and every picture has been looked at and is good.
2. `tools/copies-check.sh compileJava` prints exit 0.
3. Every id is new: `grep -r '"the_id"' src/main/java` finds only your file.
4. A copy with a set piece has a test like `SetPieceTest`: its bounds fit the world and every column comes out the same whichever order the columns are asked for.
5. `/cca copy where <label>` in the copy shows where its subject, thin point and post landed. `/cca copy find <label>` puts all three on your file.
6. No line breaks the rules under Words. `StyleTest` finds the commas.
7. The copy has been through `CopyOnServerTest`: set `CC_COPY` to its label and `JAVA_TOOL_OPTIONS` to `-Dfabric-api.gametest.filter=civilcraft-test:copy_on_server_test_*` and run `runGameTest`. Without a client it opens the copy, compares each kind of place with its drawing, walks into it from the land around, uses every item and fights the keeper to the end. What it finds is on the lines that start with `[onserver]`, and it takes about three minutes.
8. All of `test` passes and not only the tests of the copy. `MobLookTest` wants a row in `mob_builds.json` for each creature with a body, which `python tools/mob_looks.py` writes.
