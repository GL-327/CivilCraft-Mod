package com.civilcraft.core.config;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Perms;
import com.civilcraft.core.data.Json;
import com.google.gson.JsonParseException;
import com.mojang.brigadier.CommandDispatcher;
import java.io.IOException;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;

/** {@code config/civilcraft.json}. Features add public fields with their defaults; the file is rewritten on load so new fields show up. */
public final class Config {
	/** The protected radius of the Capitol. The outermost block of the designed one is 145 blocks out. A rebuild raises a smaller value to fit. */
	public int capitolRadius = 146;
	/** Tunnel copies: half-width of the area taken around the Capitol, and the work done per tick while taking and writing one. */
	public int tunnelRadius = 48;
	public int tunnelReadPerTick = 80_000;
	public int tunnelWritePerTick = 2_000;
	public int tunnelChunksPerTick = 3;
	/** Tunnel runs: the fee to sign on, minutes each copy stays open and minutes between route announcements. */
	public long transferFee = 2_500;
	public int tunnelWindowMinutes = 12;
	public int tunnelAnnounceMinutes = 40;
	/** Prebuilt structures that appear in the wild while people play. Off stops new ones; placed ones stay. */
	public boolean structureSites = true;
	/** Most structures standing in the overworld at once. Those from before update 2.0 do not count. */
	public int placesOverworld = 96;
	/** Minutes from one new structure to the next while one player is about. With two it is half as long and with three or more a third. */
	public int placeEveryMinutes = 12;
	/** When a world is full, put back the oldest opened structure that nobody is near to make room. */
	public boolean structureRecycle = false;
	public int autosaveMinutes = 5;
	public long startingPurse = 2_000;
	public long payConfirmAbove = 10_000;
	public int payCooldownSeconds = 3;
	public int electionNominationHours = 48;
	public int electionVotingHours = 48;
	/** Nomination and voting sit at the end of the cycle, so the quiet part of a term is this minus both. */
	public int electionCycleDays = 14;
	/** Players seen within this many days make up the playerbase that votes are counted against. */
	public int electionPlayerbaseDays = 14;
	/** Villagers who vote at each election, each choosing a candidate at random. */
	public int electionVillagerVotes = 100;
	public int jailMaxMinutes = 60;
	public int exileMaxHours = 24;
	public long impeachPetitionCost = 5_000;
	public int impeachPetitionDays = 7;
	public int impeachCooldownDays = 14;

	/** Share of the purse that drops on death, before perks. */
	public int deathPercent = 25;
	public int deathNoteMinutes = 15;
	/** Fee when a Credit Note is redeemed by someone other than the player it was issued to. */
	public int noteFeePercent = 5;
	/** How close a player must stand to a Banker for /withdraw. */
	public int serviceRadius = 8;
	public int shopDailyCap = 3_200;
	public int shopOverCapPercent = 50;

	public int slayerChargeRadius = 96;
	public int slayerCountdownSeconds = 5;
	public int slayerTimeLimitSeconds = 240;
	public int slayerAwayBlocks = 40;
	public int slayerAwaySeconds = 15;
	public int slayerHelperXpPercent = 25;
	/** What the altar charges to summon The Understudy. */
	public long understudyPrice = 2_500_000;
	public int understudyTimeLimitSeconds = 1_500;
	public long settlementFoundingFee = 50_000;
	public long settlementCornerstonePrice = 25_000;
	public long settlementRenameFee = 10_000;
	public int settlementMinSpawnDistance = 400;
	public int settlementMinSpacing = 300;
	public int settlementMaxMembers = 12;
	/** The founder and one more member must be in place this many days after founding, or the claim lapses. */
	public int settlementLapseDays = 7;
	public long settlementStewardDailyWithdraw = 50_000;
	/** Block reads the appeal scanner may spend per server tick, over all settlements. */
	public int settlementScanBlocksPerTick = 1000;
	public long caravanDailyBudget = 2_000_000;
	/** Chance each 250 blocks of travel that bandits wait on the road, before Safe Roads. */
	public double caravanAmbushChance = 0.08;
	public int warDeathPercent = 10;
	public int siegeOneInDays = 14;
	public int siegeHour = 21;
	/** Total appeal that makes the HSB stock signal read 1 (normal). */
	public int appealSignalBaseline = 2_000;
	public long skillRespecCost = 50_000;
	public int skillFreeRespecDays = 30;
	public double skillXpMultiplier = 1;
	/** Whether profiles still owed the one-time skill XP rebase get it when they load. Off, nothing is changed or paid. */
	public boolean xpRebase = true;
	/** Whether a part of the mod whose repeating tasks fail ten times in a minute is paused until an admin resets it. Off, failures are only logged. */
	public boolean circuitBreaker = true;
	/** Whether the fishing system decides what a rod brings up. Off, rods catch what the game gives and no fish, creature or log entry is made. */
	public boolean fishing = true;
	/** Whether Poseidon's Trident carries its holder. Off, it is a weapon and nothing more. */
	public boolean tridentFlight = true;
	/** The most blocks a second the trident reaches, after six seconds of holding on. */
	public double tridentTopSpeed = 100;
	/** Mana a second the trident takes at the start of a flight. */
	public double tridentManaPerSecond = 12;
	/** Seconds of flight after which that cost has doubled, and doubled again. Half as long again in water or rain. */
	public double tridentManaDoubling = 1;
	/** Whether The Songbird's Requiem does anything of its own: the crouched slam, the launch, the whistle and the price of a miss. Off, it is a mace and nothing more. */
	public boolean songbird = true;
	/** Blocks a second the Requiem's holder can fall at most when crouched in the air. */
	public double songbirdDiveSpeed = 70;
	/** How many times the usual smash bonus for each block fallen a crouched Requiem slam gets. */
	public double songbirdSmashMultiplier = 2.5;
	/** Blocks of fall after which a crouched slam stops getting harder. */
	public double songbirdSmashMost = 40;
	/** Blocks of a crouched fall that cost nothing extra when the slam misses. */
	public double songbirdMissGrace = 4;
	/** Blocks of a crouched fall that miss and take the whole of the holder's health. Below that it takes a share, rising fast. */
	public double songbirdMissLethal = 13;
	/** Blocks the Requiem's launch throws its holder up. */
	public double songbirdLaunchHeight = 14;
	/** Seconds before the Requiem can launch again. */
	public double songbirdLaunchCooldown = 9;

	/** Whether the trials of Valhalla run. Off, nobody makes progress and the hall's clues stay quiet. */
	public boolean valhallaTrials = true;
	/** Courage: blocks a player must fall into the pool. */
	public double valhallaLeapFall = 20;
	/** Mercy: seconds the fed wolf must stay alive. */
	public int valhallaMercySeconds = 40;
	/** Patience: seconds to stand still by the raven. */
	public int valhallaPatienceSeconds = 90;
	/** Strength: seconds with the shield raised between the fighters, and the seconds it may be down before the try fails. */
	public int valhallaShieldSeconds = 20;
	public double valhallaShieldGapSeconds = 3;
	/** Giving: experience levels the well takes. */
	public int valhallaWellLevels = 10;
	/** Seconds before a failed trial can be tried again. */
	public int valhallaRetrySeconds = 10;

	/** Whether Mjolnir works at all. Off, it is a heavy lump: the podium and the one-per-world record still keep it in order. */
	public boolean mjolnir = true;
	/** Mjolnir's blow: lightning on every hit that chains to a few more enemies. */
	public boolean mjolnirMelee = true;
	/** Throwing it and calling it back. */
	public boolean mjolnirThrow = true;
	/** Flying with it, spending the storm charge. */
	public boolean mjolnirFlight = true;
	/** Calling and clearing thunderstorms. */
	public boolean mjolnirWeather = true;
	/** The storm call that strikes an area. */
	public boolean mjolnirStorm = true;
	/** Less damage from lightning, fire, explosions and falls while holding it, and slower hunger. */
	public boolean mjolnirMight = true;
	/** Whether the lightning of Mjolnir may light fires on blocks. Off, it never does. */
	public boolean mjolnirBlockFire = false;
	/** Days away from the podium, with nobody known to hold it, after which it goes back. 0 turns this off. */
	public double mjolnirAwayDays = 14;
	/** Enemies a blow's lightning jumps to after the first, how far each jump may reach, the share of the blow the first jump deals and what each later jump keeps. */
	public int mjolnirChainTargets = 3;
	public double mjolnirChainRadius = 6;
	public double mjolnirChainShare = 0.5;
	public double mjolnirChainFalloff = 0.6;
	/** Extra push a blow gives, in the units of a vanilla knockback. */
	public double mjolnirKnockback = 0.9;
	/** The throw: blocks it can go, blocks a tick, what it deals as a multiple of a blow, seconds before it can be thrown again. */
	public double mjolnirThrowRange = 28;
	public double mjolnirThrowSpeed = 1.7;
	public double mjolnirThrowBlows = 1.5;
	public double mjolnirThrowCooldown = 3;
	/** The storm charge, in points. Flight spends {@code mjolnirChargeDrain} a tick. At rest it gains {@code mjolnirChargeRefill} a tick, times the factor in rain or thunder. */
	public double mjolnirChargeMax = 100;
	public double mjolnirChargeDrain = 0.6;
	public double mjolnirChargeRefill = 0.04;
	public double mjolnirRainFactor = 4;
	public double mjolnirThunderFactor = 8;
	/** The share of a full charge a flight needs to start. */
	public double mjolnirSpinShare = 0.2;
	/** Flight: blocks a tick at the start and at the top (30 a second is the top), ticks to reach the top, degrees it may turn in a tick. */
	public double mjolnirFlightStart = 0.55;
	public double mjolnirFlightTop = 1.5;
	public int mjolnirFlightRamp = 80;
	public double mjolnirTurnDegrees = 7;
	/** The storm call: strikes, the radius they fall in, ticks of warning, what each deals as a multiple of a blow, the reach, seconds before another. */
	public int mjolnirStormStrikes = 7;
	public double mjolnirStormRadius = 7;
	public int mjolnirStormWarning = 36;
	public double mjolnirStormBlows = 1.2;
	public double mjolnirStormRange = 40;
	public double mjolnirStormCooldown = 20;
	/** Minutes between two calls of the weather by anyone. */
	public double mjolnirWeatherMinutes = 10;
	/** The share of lightning, fire, explosion and fall damage it takes away, and of everything else. */
	public double mjolnirToughHard = 0.8;
	public double mjolnirToughSoft = 0.15;
	/** The slow an unworthy holder is under, in percent. */
	public int mjolnirUnworthySlow = 70;
	/** Whether the lab desks answer and an open doorway takes people through. Off, a desk shows a dark screen and nobody is moved. */
	public boolean labs = true;
	/** Copies nobody may dial for now, by label such as "B7", or whole lines by number such as "7". Files keep what they had. Read again on /cca reload. */
	public java.util.List<String> closedCopies = new java.util.ArrayList<>();
	/** How much of the effect budget is used, from 0 to 1. Lower it when the server or its players struggle. Warnings of a boss's blows are always drawn. */
	public double effectAmount = 1;
	/** Whether factions can be started, joined, left or changed. Off, everybody keeps their faction, its land and its perks and the screens stay shut. A new settlement still gets a faction. */
	public boolean factions = true;
	/** Whether the election clock runs. Off, it stands still where it was, everybody in office stays and nobody can vote or stand down. */
	public boolean elections = true;
	/** Whether the Mining Licence does its work and sells grades. Off, grades and pockets are kept, blocks mined still count and mining is plain. */
	public boolean licence = true;
	/** Whether the stores buy things nobody wrote a price for, at a price worked out from their recipes. Off, they turn those away. */
	public boolean derivedPrices = true;
	/** Whether the stores buy anything from players. Off, they go on selling. For the day somebody finds a way to print coins. */
	public boolean storeBuying = true;
	/** Whether warp raises the levels and tiers of mobs that spawn. Off, they spawn as they would where the warp is nothing. */
	public boolean warpTiers = true;
	/** Whether /issue and /issuelog take reports from opped players. Off until the owner turns it on for a server. */
	public boolean issueBridge = false;
	/** Whether the fixer may change the running game for reports. /issue off and /issue on flip it. Reports are saved either way. */
	public boolean issueFixing = true;
	/** The uuids of the players who may send reports. Empty means every opped player. */
	public java.util.List<String> issueAllowlist = new java.util.ArrayList<>();
	/** Dials for every boss fight (slayers, world bosses, sea creatures, sieges): raise or lower these before touching single bosses. */
	public double bossHealthMultiplier = 1;
	/** Whether the Laser Drill can be placed and runs. Off, placed drills keep their contents and wait. */
	public boolean laserDrill = true;
	/** How many Laser Drills one player may have placed at once. */
	public int drillsPerPlayer = 3;
	/** The most blocks all the rigs together may cut in one server tick. */
	public int drillBlocksPerTick = 96;
	/** Whether an HPEBM beam held on a block breaks it, where the wielder may break blocks. */
	public boolean beamsBreakBlocks = true;
	/** Whether every player carries the menu compass in the ninth hotbar slot. A right click with it opens /cc. */
	public boolean menuCompass = true;
	/** Whether someone who joins for the first time has the hub opened for them with the three first steps marked. */
	public boolean firstJoinGuide = true;
	/** New players are put into the walk through the Capitol when they first join. */
	public boolean tutorialOnJoin = true;
	/** Whether autoclickers, nukers and the mining of someone who sees through stone are refused or reported to the admins online. */
	public boolean antiCheat = true;
	/** Whether ore with solid rock on every side is sent to clients as that rock, so an x-ray client has nothing to find. */
	public boolean antiXray = true;
	/** Whether holding Tab shows each player their stats above the list of players and what their next research needs below it. */
	public boolean tabMenu = true;
	/** Whether using a weapon raises the mastery of its type, which adds a little damage with that type. */
	public boolean weaponMastery = true;
	/** Whether mobs in the Nether are stronger than above ground and some of them are marked, with a move of their own. */
	public boolean netherChallenge = true;
	/** Whether custom mobs wear their own look: painted skins, head models and the shells that ride on them. Off leaves the vanilla look. */
	public boolean mobLooks = true;
	/** Whether a looked mob with a skin in the resource pack gets a player shaped body drawn with it, instead of worn suit pieces. */
	public boolean mobBodies = true;
	/** Whether heat builds on players in the Nether, and how fast against the usual: 0.5 is half as fast. */
	public boolean netherHeat = true;
	public double netherHeatRate = 1;
	/** Whether the ground of the Nether strikes at the players on it: vents, embers, wails, spores and static. */
	public boolean netherHazards = true;
	/** Whether the End pushes back: thinning, its hazards, stronger and marked mobs, the rebuilt dragon fight and the outer island finds. */
	public boolean endUpdate = true;
	/** Whether custom gear gives nothing, and its abilities stay quiet, until its research node is done and the skill level for its tier is reached. Admins and creative players are never held back. */
	public boolean itemGates = true;
	public double bossDamageMultiplier = 1;

	/** Whether a boss holds still and has its file read out to the players in the fight when it wakes. */
	public boolean bossFiles = true;

	/** Whether players on Bedrock (told apart by the client brand Geyser sends) get wider name plates, a text compass and aim help. */
	public boolean bedrockHelp = true;
	/** Players whose platform is set by hand, by name or id, to "bedrock" or "java". Beats the client brand. */
	public Map<String, String> platformOverrides = new LinkedHashMap<>();
	/** Blocks away a Bedrock player sees name plates, when that is further than the Near or Far setting they chose. */
	public int bedrockPlateRadius = 64;
	/** Lines the text compass writes in the sidebar for a Bedrock player, and the furthest thing it points at. */
	public int bedrockCompassLines = 3;
	public int bedrockCompassRange = 600;
	/** Whether Bedrock players get aim help at all. Each of them can still turn it off. */
	public boolean bedrockAim = true;
	/** Degrees either side of where a Bedrock player looks inside which a swing that just missed still lands on a hostile mob. */
	public double bedrockMeleeCone = 12;
	/** Blocks past the weapon's reach that a swing that just missed still counts. */
	public double bedrockMeleeSlack = 0.6;
	/** Degrees either side of the line of an arrow or thrown weapon inside which it bends toward the nearest target. */
	public double bedrockRangedCone = 7;
	/** The most an arrow bends in one tick, in degrees, how many ticks it may bend for and how far away a target may be. */
	public double bedrockRangedBend = 1.5;
	public int bedrockRangedTicks = 12;
	public double bedrockRangedRange = 48;
	/** How wide the cones are against another player, as a share of their width against a mob. */
	public double bedrockPlayerCone = 0.5;
	/** Ticks added before the death question is first shown to a Bedrock player, whose client is slower to be ready. */
	public int bedrockDeathDelay = 50;
	/** /tpa: how long a request waits for an answer, the wait before the next trip and the standing-still time before the jump. */
	public int tpaTimeoutSeconds = 60;
	public int tpaCooldownSeconds = 120;
	public int tpaWarmupSeconds = 5;

	public int auctionMaxListings = 14;
	/** Listing fee on the asking price, paid up front and never refunded. */
	public int auctionListingFeeBps = 100;
	public long auctionMinListingFee = 100;
	/** Cut of the final price the house keeps, on top of the sales tax. */
	public int auctionSaleFeeBps = 300;
	/** Days and times (server time zone) the Underground Auction opens, e.g. "WED 20:00". */
	public List<String> undergroundSchedule = new ArrayList<>(List.of("WED 20:00", "SUN 20:00"));
	public int undergroundMinutes = 45;
	/** Chat announcements this many minutes before an event. */
	public List<Integer> undergroundAnnounceMinutes = new ArrayList<>(List.of(60, 10));
	/** How close to the stage a bidder has to stand. */
	public int undergroundRadius = 24;
	public long undergroundBudgetVarra = 30_000_000;
	public long undergroundBudgetOstrin = 20_000_000;
	public long undergroundBudgetPellMoreau = 10_000_000;

	public int riftIntervalMinutes = 45;
	public int riftMinDistance = 120;
	public int riftMaxDistance = 300;
	public int riftCapitolBuffer = 200;
	public int riftOpenMinutes = 20;
	public int riftFesterMinutes = 30;
	public int riftFesterRadius = 200;
	public int riftActivationRadius = 40;
	public int nemesisCap = 12;
	public int nemesisFirstHuntMinutes = 4;
	public int nemesisHuntMinutes = 20;
	public int seasonLengthDays = 7;

	/** Server-time clock times of the world boss events; the three bosses rotate through them in order. */
	public List<String> worldBossTimes = new ArrayList<>(List.of("14:00", "21:00"));
	/** The beacon rises and the coordinates are announced this long before. */
	public int worldBossCountdownMinutes = 5;
	public int worldBossDespawnMinutes = 10;
	public int worldBossMaxParticipants = 15;
	public int worldBossMinClaimDistance = 200;
	/** An event whose start is missed by more than this (the server was down) is skipped, not run late. */
	public int eventLateStartMinutes = 3;
	/** Weekly start of the Great Hunt, e.g. "SAT 19:00", and how long it lasts. */
	public String greatHuntStart = "SAT 19:00";
	public int greatHuntMinutes = 90;
	public List<Integer> greatHuntAnnounceMinutes = new ArrayList<>(List.of(1440, 60, 5));

	/** Miscopy effects, all scaled by the warp: size spread, watcher chance and floater chance at full warp. */
	public double miscopyScaleSpread = 0.6;
	public double miscopyWatcherChance = 0.15;
	public double miscopyFloaterChance = 0.25;
	/** Chance that a freshly rolled wild hostile mob becomes one of the miscopied creatures, shared out between the kinds that fit the spot. */
	public double miscopyMobChance = 0.06;
	public int miscopyFloaterChunks = 5;
	public int miscopyFloaterCapPerPlayer = 12;
	/** Fallen contractors in the home world: one chunk in this many, only where the warp is at least the second number. */
	public int driusCorpseOdds = 80;
	public int driusCorpseWarp = 10;
	/** How long the suit stays locked after a protocol breach, and the quiet minutes before a no-mission reminder. */
	public int driusLockSeconds = 6;
	public int driusNudgeMinutes = 10;
	public int miscopySunriseSeconds = 12;

	/** Whether players are given the fresh look, the second pack in which the game's own things are solid in the hand. Each of them can turn it off in /cc settings. */
	public boolean freshLook = true;
	/** Where the fresh look is downloaded from when the server does not hand out its own packs, with its SHA-1. Empty while Polymer hosts them. */
	public String freshLookUrl = "";
	public String freshLookSha1 = "";
	/** Whether the copies' ground is warped and worn with depth. Off, every copy is the original world's ground and only what lives there goes wrong. */
	public boolean copyTerrainFaults = true;
	/** For testing. While true every copy counts as open to every player, 103.5 too. Nothing is written to anybody's record, so turning it off gives everyone back what they had earned. */
	public boolean copiesOpenToAll = false;
	/** How many chunks the great copies send to somebody in them, if the server's own view distance is less. They are built to be seen from far off. A player's own render distance still counts, and 0 leaves them at the server's. */
	public int greatCopyChunks = 16;
	/** Whether the Copy Transit Device works. Off, it stays a dormant item and the tunnel runs are the only way down. */
	public boolean tunnelDevice = true;
	/** The file level a player needs before the system lets them through to copy 101. */
	public int heavenLevel = 40;

	private static Config current = new Config();

	public static Config get() {
		return current;
	}

	public static void init() {
		load(FabricLoader.getInstance().getConfigDir().resolve("civilcraft.json"), true);
		CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) -> registerCommand(dispatcher));
	}

	/** Reads the file and makes it current. A broken file is set aside at startup; on a reload it is left alone and the old values stay. */
	static boolean load(Path file, boolean setAsideIfBroken) {
		Config loaded = null;
		if (Files.exists(file)) {
			try (Reader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
				loaded = Json.GSON.fromJson(reader, Config.class);
			} catch (JsonParseException | IOException e) {
				CivilCraft.LOGGER.error("Could not read {}: {}", file, e.getMessage());
			}
			if (loaded == null) {
				if (!setAsideIfBroken) {
					return false;
				}
				Json.quarantine(file);
			}
		}
		// A reload with no file keeps what is running and writes it back. Only a start without a file begins from the defaults.
		current = loaded != null ? loaded : setAsideIfBroken ? new Config() : current;
		save(file);
		return true;
	}

	/** Writes the running values to the file, after a command changed one. True if it was written. */
	public static boolean save() {
		return save(FabricLoader.getInstance().getConfigDir().resolve("civilcraft.json"));
	}

	static boolean save(Path file) {
		try {
			Json.writeAtomically(file, Json.GSON.toJson(current));
			return true;
		} catch (IOException e) {
			CivilCraft.LOGGER.error("Could not write {}", file, e);
			return false;
		}
	}

	private static void registerCommand(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(Commands.literal("cca")
			.then(Commands.literal("reload").requires(Perms.admin()).executes(context -> {
				Path file = FabricLoader.getInstance().getConfigDir().resolve("civilcraft.json");
				boolean missing = !Files.exists(file);
				boolean ok = load(file, false);
				if (ok) {
					com.civilcraft.core.guide.Changelog.reload();
				}
				context.getSource().sendSystemMessage(Component.literal(!ok ? "Config is unreadable, keeping the old values. See the log."
					: (missing ? "civilcraft.json was missing. The running values are kept and written back to it. " : "Config and changelog reloaded. ")
					+ "Item and mob text, recipes, structures and boss briefings are in the code and need a restart. /reload covers loot tables and data pack files."));
				return ok ? 1 : 0;
			})));
	}
}
