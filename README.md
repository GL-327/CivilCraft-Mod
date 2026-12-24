# CivilCraft Reimagined

An economy, a government and an RPG for a small Minecraft survival server, in one Fabric mod that runs on the server only. Players join with the plain game. The server sends them a resource pack and everything else happens on its side.

| | |
|---|---|
| Minecraft | 26.4 |
| Loader | Fabric 0.20.1 or newer, with Fabric API |
| Java | 25 |
| Built for | 30 to 40 players on normal terrain |
| Bedrock | works through Geyser, with menus made for touch |

## The idea

A company called MFLUX opened a tunnel, sent people through it and then went quiet. The players wake up on the site it left behind. The pay office still pays, the market still trades and somebody still has to be elected. Past the edge of the site stand wrecked labs, and each of them opens on a world that was made from one small thing.

Nothing in the game explains this. Players work it out from the paperwork they find. The whole story is in [docs/LORE.md](docs/LORE.md), which spoils all of it.

## What is in it

**Money.** A bank with loans and a credit score, stores, an order book market, stocks, an auction house and an underground auction twice a week. Market makers keep prices moving when few people are online.

**Power.** Elections for a Chair, a Vice Chair and a Judge. The Chair sets the taxes and picks the perks everybody lives with. People who disagree have parties, impeachment and coups.

**Land.** Factions found towns, towns grow by what is built in them and grown towns run caravans, fight wars and sit through sieges at night.

**Fighting.** Seven bounty bosses with tiers, world bosses on a schedule, rifts in the wild and a nemesis that remembers who it killed. Every hit goes through one damage pipeline with real stats behind it.

**Gear.** Several thousand custom items with rarities, abilities, set bonuses, reforges, enchants, relics and pets. Each has a flat icon for the pack and a solid model for the hand.

**Growing.** Skills with perk trees, collections, a bestiary, weapon mastery, a mining licence, a fishing log and a research tree that opens recipes.

**The copies.** Seventy six worlds behind the labs. Each has its own land, ores, creatures, gear, buildings and a keeper. You see a copy through its doorway before you step in.

**The Capitol.** A walled city with a monorail that holds every station in one place. Nobody can be hurt there.

## Running a server

1. Build the jar or take one from `build/libs/` and put it in `mods/` next to Fabric API.
2. Start the server once. It writes `config/civilcraft.json` with every setting and its default.
3. Polymer hosts the resource pack. If players connect through a proxy or another port, set the address in `config/polymer/auto-host.json`.
4. Stand somewhere flat and dry. Run `/cca capitol set` and then `/cca capitol build`. That levels a circle about 146 blocks out and raises the city in roughly ten seconds.

Change settings while the server runs and take them in with `/cca reload`. If fights are too hard or too easy, start with `bossHealthMultiplier` and `bossDamageMultiplier`.

Player and world data are JSON files in the world folder under `civilcraft/`. Back that folder up with the world.

## Commands

For players:

| Command | What it opens or does |
|---|---|
| `/cc` | The hub with everything on one screen |
| `/tutorial`, `/guide`, `/news` | Learn the game, look something up, see what changed |
| `/spawn`, `/back`, `/where` | To the Capitol, back again and directions inside it |
| `/recipe`, `/customitems`, `/craft` | Look items up and make them |
| `/skills`, `/collections`, `/research`, `/stats` | Progress |
| `/bank`, `/market`, `/ah`, `/pay`, `/trade` | Money |
| `/gov`, `/f`, `/town`, `/caravan` | Politics, factions and towns |
| `/bounty`, `/bestiary`, `/records`, `/fishlog` | Bosses, creatures, paperwork and fish |

For operators everything sits under `/cca`:

| Command | Use |
|---|---|
| `capitol`, `station` | Place the city and its stations |
| `give`, `coins`, `skills`, `slayer`, `inheritance` | Hand things out |
| `economy`, `ledger`, `market`, `underground` | Watch the money and drive the markets |
| `politics`, `settlement`, `caravan`, `war`, `siege` | Move elections, towns and wars along |
| `event`, `rift`, `nemesis`, `season`, `crisis` | Start events |
| `copy`, `lab`, `miscopy` | Open and visit the copies |
| `research`, `records` | Unlock research and hand out records |
| `anticheat`, `breaker`, `version`, `pack`, `restart`, `reload` | Keep the server healthy |

## Building and testing

```
./gradlew build
```

The jar lands in `build/libs/`. The build runs two sets of tests:

- **Unit tests** cover rules, prices, tables, land and structures. Run them alone with `./gradlew test`.
- **Server tests** start a headless server with the mod on it. Run them alone with `./gradlew runGameTest`, or a few with `-Ponly=ways_test_*`.

A third set starts a real client and takes screenshots into `build/run/clientGameTest/screenshots`:

```
./gradlew runClientGameTest -Ptests=items
```

`smoke` is the default. Other names are `menus`, `hud`, `models`, `vfx`, `combat`, `city`, `labs` and `copies`. On Windows the client refuses to open on your own desktop. Start it on a hidden one with `tools\run-hidden.ps1` or add `-Pvisible` to watch it.

## Finding your way in the code

```
src/main/java/com/civilcraft/
  core/         scheduler, saving, profiles, menus, sidebar, config
  stats/        stats, mana and the damage pipeline
  items/        items, recipes, sets, enchants, reforges, relics, pets
  mobs/         mob profiles, tiers, loot, boss fights
  economy/      coins, bank, shops, market, stocks, auctions
  politics/     elections, offices, taxes, parties, coups
  faction/      factions, perks and votes
  settlement/   towns, citizens, caravans, wars, sieges
  slayer/       bounty bosses, one file per family
  world/        the Capitol, stations, protection, events
  world/copies/ the copies, one file each in kinds/
  world/labs/   labs, desks and doorways
  vfx/          effects made of display entities, sent as packets only
  mixin/        the places where the game itself had to be patched
structures/     every building as a JSON spec
look/           an optional pack for the game's own items
tools/          Python scripts that draw models, icons and buildings
docs/           lore, a list of places and how to write a copy
```

Vanilla health is shown on a larger scale: one point of it is 5 HP and a player's maximum is their Health stat.

## Adding things

- **An item, a set or a recipe** is a row in one of the files in `items/content`.
- **A model** is a JSON file in `assets/civilcraft/models/item`, named on the item with `.model("name")`. [tools/README.md](tools/README.md) shows how to draw one.
- **A boss** extends `BossFight`. `mobs/example/BarrowBrute.java` is a small one to start from.
- **A station** is one `StationTypes.register` call. `world/station/Workbench.java` is the shortest example.
- **A copy** is one file in `world/copies/kinds`, one line in `AllCopies` and its buildings in `structures/`. [docs/copies-authoring.md](docs/copies-authoring.md) goes through it step by step.

Item stacks cannot be made while the mod is still loading. Keep the `Item` or a supplier in a static field and make the stack when you need it.

## License

All rights reserved.
