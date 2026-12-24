package com.civilcraft.world.labs;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Sys;
import com.civilcraft.settlement.Settlement;
import com.civilcraft.settlement.Settlements;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.structure.Held;
import com.civilcraft.world.structure.PlacedSite;
import com.civilcraft.world.structure.Structures;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.function.IntBinaryOperator;
import java.util.function.Predicate;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BuiltinStructureSets;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import org.jspecify.annotations.Nullable;

/**
 * The lab cities: whole research campuses put together from pieces ({@link CityPlan}), rare and on a grid fixed by the seed. Each stands on
 * the ground in its grid square that has to move the least for it ({@link CitySpots}), as long as nobody ever spent time there. It goes up
 * a little in every tick ({@link CityWorks}) while whoever is on the way there cannot see it yet. A city with the ring hall has a doorway
 * in it.
 */
final class LabCities {
	static final class City {
		String key = "";
		/** Which way of building them it is planned for, {@link #EDITION} today. Nought were the small ones of before. */
		int edition;
		long seed;
		int x;
		int z;
		/** Quarter turns clockwise. The gate of a city that is not turned is on its north side. */
		int turn;
		/** The other ground it could have, best first, as x, z and turn. */
		List<int[]> others = new ArrayList<>();
		/** An admin asked for it, so it goes up where it was asked for, whoever looks on. */
		boolean ordered;
		/** How far it is: 0 not begun, 1 its ground is being worked, 2 its pieces go down, 3 they are down. */
		int stage;
		/** The ground course of each terrace, once its ground is being worked. */
		int @Nullable [] levels;
		/** The piece that goes down next. */
		int next;
		boolean built;
		boolean hall;
		/** Nowhere in its square would take it. */
		boolean gaveUp;
		@Nullable String door;
		/** Who has been there. */
		Set<String> seen = new HashSet<>();
	}

	static final class Data {
		Map<String, City> cities = new LinkedHashMap<>();
	}

	private static final int EDITION = 2;
	/** One square of this many blocks a side may hold a city. */
	static final int GRID = 2_800;
	/** The chance a square holds one, out of 100. */
	static final int CHANCE = 35;
	/** The middle of a city is at least this share of a square away from its edges. */
	private static final double EDGE = 0.15;
	/** No city nearer the Capitol than this. */
	static final int NEAREST = 2_500;
	/** No city nearer a wrecked lab than this. */
	static final int LAB_SPACE = 600;
	/** A city goes up when somebody is this close to its edge. It takes longer than anything else, so it starts further out. */
	private static final int AHEAD = 420;
	/** Nobody may be closer than this to its edge when it begins. */
	private static final int UNSEEN = 170;
	/** Ground somebody stood on for longer than this many ticks may have something of theirs on it. */
	private static final int LIVED = 20 * 60;
	private static final int CLAIM_SPACE = 96;
	/** How many spots are looked for, so that one that is taken does not cost a square its city. */
	private static final int SPOTS = 6;
	/** Villages and what else is too large to build over, at least this many chunks away. */
	private static final List<ResourceKey<StructureSet>> LARGE = List.of(BuiltinStructureSets.VILLAGES, BuiltinStructureSets.PILLAGER_OUTPOSTS, BuiltinStructureSets.WOODLAND_MANSIONS);
	private static final int LARGE_SPACE = 11;
	private static final int PERIOD = 40;

	private static final JsonStore<Data> STORE = JsonStore.open("lab_cities.json", Data.class, Data::new);
	/** Squares that hold no city, as far as anybody has looked since the server started. */
	private static final Set<String> NONE = new HashSet<>();
	private static final Map<Long, CityPlan.City> PLANS = new LinkedHashMap<>();
	/** The square whose ground is being looked over. */
	private static @Nullable String looking;
	private static @Nullable CityWorks works;
	private static @Nullable City rising;

	private LabCities() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			forget();
			// What a build before update 2.0 had planned but never put up is planned anew.
			STORE.get().cities.values().removeIf(city -> !city.built && city.edition < EDITION);
			Tasks.every(PERIOD, LabCities::tick);
			Tasks.every(1, LabCities::work);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> forget());
		Tasks.mustEnd(() -> works != null);
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("cca")
			.then(Commands.literal("lab").requires(Perms.admin())
				.then(Commands.literal("city").executes(c -> here(c.getSource()))))));
	}

	private static void forget() {
		NONE.clear();
		looking = null;
		works = null;
		rising = null;
	}

	static List<City> all() {
		return List.copyOf(STORE.get().cities.values());
	}

	static CityPlan.City plan(City city) {
		if (PLANS.size() > 40) {
			PLANS.clear();
		}
		return PLANS.computeIfAbsent(city.seed, CityPlan::layout);
	}

	/** The seed of the city of a grid square, or null when the square has none. Pure: the world's seed and the square decide. */
	static @Nullable Long chosen(long seed, int cellX, int cellZ) {
		return Math.floorMod(Noise.hash(seed ^ 0x1AB_C171L, cellX, cellZ), 100L) >= CHANCE ? null : (Long) Noise.hash(seed, cellX, cellZ);
	}

	// when and where

	private static void tick() {
		ServerLevel level = Tasks.server().overworld();
		Set<String> looked = new HashSet<>();
		for (ServerPlayer player : level.players()) {
			int cellX = Math.floorDiv(player.getBlockX(), GRID);
			int cellZ = Math.floorDiv(player.getBlockZ(), GRID);
			for (int dx = -1; dx <= 1; dx++) {
				for (int dz = -1; dz <= 1; dz++) {
					if (looked.add(key(cellX + dx, cellZ + dz)) && !NONE.contains(key(cellX + dx, cellZ + dz)) && !STORE.get().cities.containsKey(key(cellX + dx, cellZ + dz))) {
						look(level, cellX + dx, cellZ + dz);
					}
				}
			}
		}
		for (City city : STORE.get().cities.values()) {
			if (city.built) {
				greet(level, city);
			} else if (!city.gaveUp) {
				ahead(level, city);
			}
		}
	}

	private static String key(int cellX, int cellZ) {
		return cellX + "," + cellZ;
	}

	/** Has another thread look for the ground of a square's city, one square at a time. */
	private static void look(ServerLevel level, int cellX, int cellZ) {
		String key = key(cellX, cellZ);
		Long seed = chosen(level.getSeed(), cellX, cellZ);
		if (seed == null) {
			NONE.add(key);
			return;
		}
		if (looking != null) {
			return;
		}
		looking = key;
		BlockPos capitol = Capitol.center();
		CompletableFuture.supplyAsync(finder(level, cellX, cellZ, seed, capitol), LabCities::aside).whenComplete((spots, error) -> Tasks.hand(() -> {
			if (!key.equals(looking) || level != Tasks.server().overworld()) {
				return;
			}
			looking = null;
			if (error != null) {
				CivilCraft.LOGGER.warn("No ground was found for the lab city of {}: {}", key, error.toString());
				NONE.add(key);
				return;
			}
			City city = new City();
			city.key = key;
			city.edition = EDITION;
			city.seed = seed;
			city.hall = CityPlan.hasHall(seed);
			spots.forEach(spot -> city.others.add(new int[] {spot.x(), spot.z(), spot.turn()}));
			STORE.get().cities.put(key, city);
			move(city);
			CivilCraft.LOGGER.info("Lab city {} {}", key, city.gaveUp ? "has no ground in its square" : "will stand at " + city.x + " " + city.z + ", ground moves by " + Math.round(spots.getFirst().cost() * 10) / 10.0);
		}));
	}

	/** Has a thread of its own do something that takes seconds. The game's own threads make land, and a small server has only one or two of them. */
	static void aside(Runnable work) {
		Thread.ofPlatform().daemon().name("lab-city").priority(Thread.MIN_PRIORITY).start(work);
	}

	private static java.util.function.Supplier<List<CitySpots.Spot>> finder(ServerLevel level, int cellX, int cellZ, long seed, BlockPos capitol) {
		ChunkGenerator generator = level.getChunkSource().getGenerator();
		RandomState random = level.getChunkSource().randomState();
		var structures = level.getChunkSource().getGeneratorState();
		List<Holder<StructureSet>> large = structures.possibleStructureSets().stream().filter(set -> LARGE.stream().anyMatch(set::is)).toList();
		List<int[]> labs = Labs.all().stream().map(lab -> new int[] {lab.x, lab.z}).toList();
		IntBinaryOperator ground = (x, z) -> generator.getFirstOccupiedHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, level, random);
		Predicate<int[]> open = at -> Math.hypot(at[0] - capitol.getX(), at[1] - capitol.getZ()) >= NEAREST
			&& labs.stream().noneMatch(lab -> Math.hypot(at[0] - lab[0], at[1] - lab[1]) < LAB_SPACE)
			&& large.stream().noneMatch(set -> structures.hasStructureChunkInRange(set, at[0] >> 4, at[1] >> 4, LARGE_SPACE));
		int sea = generator.getSeaLevel();
		return () -> CitySpots.find(CityPlan.layout(seed), ground, sea, (int) ((cellX + EDGE) * GRID), (int) ((cellZ + EDGE) * GRID), (int) ((cellX + 1 - EDGE) * GRID),
			(int) ((cellZ + 1 - EDGE) * GRID), capitol.getX(), capitol.getZ(), open, SPOTS);
	}

	/** Gives a city the next of its spots. */
	private static void move(City city) {
		if (city.others.isEmpty()) {
			city.gaveUp = true;
		} else {
			int[] to = city.others.removeFirst();
			city.x = to[0];
			city.z = to[1];
			city.turn = to[2];
		}
		STORE.markDirty();
	}

	/** How far somebody is from the edge of a city. */
	private static double off(City city, CityPlan.City plan, double x, double z) {
		int[] at = CityPlan.turned(-city.turn, (int) x - city.x, (int) z - city.z);
		return CityLand.out(plan, at[0], at[1]);
	}

	private static boolean near(ServerLevel level, City city, CityPlan.City plan, int blocks) {
		return level.players().stream().anyMatch(player -> !player.isSpectator() && off(city, plan, player.getX(), player.getZ()) < blocks);
	}

	/** Keeps the land of a city loaded, and has it made where it was never made. True once all of it is there. */
	private static boolean held(ServerLevel level, City city, CityPlan.City plan) {
		int half = (plan.to() - plan.from()) / 2 + CityLand.BLEND + 8;
		int reach = CityPlan.HALF + CityLand.BLEND + 8;
		boolean there = true;
		int lands = (half + reach - 1) / reach;
		for (int i = 0; i < lands; i++) {
			int[] at = CityPlan.turned(city.turn, 0, -half + reach + i * 2 * (half - reach) / Math.max(1, lands - 1));
			there &= Held.ask(level, city.x + at[0], city.z + at[1], reach, PERIOD * 3);
		}
		return there;
	}

	/** Has a city's land made while whoever is on the way there cannot see it yet, and begins with the city once it is there. */
	private static void ahead(ServerLevel level, City city) {
		CityPlan.City plan = plan(city);
		if (!city.ordered && !near(level, city, plan, AHEAD) || !held(level, city, plan) || works != null) {
			return;
		}
		if (city.stage == 0 && !city.ordered) {
			if (near(level, city, plan, UNSEEN)) {
				return;
			}
			String taken = taken(level, city, plan);
			if (taken != null) {
				CivilCraft.LOGGER.info("Lab city {} cannot stand at {} {}: {}", city.key, city.x, city.z, taken);
				move(city);
				return;
			}
		}
		rising = city;
		works = new CityWorks(level, city, plan(city), STORE::markDirty);
	}

	private static void work() {
		if (works == null || rising == null) {
			return;
		}
		ServerLevel level = Tasks.server().overworld();
		// It stands still while its land is away, as when a restart cut it short.
		if (Tasks.tick() % 20 == 0 && !held(level, rising, plan(rising)) || !works.step()) {
			return;
		}
		rising.built = true;
		works = null;
		rising = null;
		STORE.markDirty();
	}

	/** Why a city cannot have the ground it was given, or null. */
	private static @Nullable String taken(ServerLevel level, City city, CityPlan.City plan) {
		int[] box = CityPlan.turned(city.turn, -CityPlan.HALF - CityLand.BLEND, plan.from() - CityLand.BLEND, 2 * (CityPlan.HALF + CityLand.BLEND) + 1, plan.to() - plan.from() + 1 + 2 * CityLand.BLEND);
		int x = city.x + box[0];
		int z = city.z + box[1];
		if (!level.getWorldBorder().isWithinBounds(x, z) || !level.getWorldBorder().isWithinBounds(x + box[2], z + box[3])) {
			return "it would cross the world border";
		}
		for (int chunkX = x >> 4; chunkX <= x + box[2] >> 4; chunkX++) {
			for (int chunkZ = z >> 4; chunkZ <= z + box[3] >> 4; chunkZ++) {
				LevelChunk chunk = level.getChunk(chunkX, chunkZ);
				if (chunk.getInhabitedTime() > LIVED) {
					return "somebody has spent time there";
				}
				BlockPos middle = new BlockPos((chunkX << 4) + 8, level.getSeaLevel() + 1, (chunkZ << 4) + 8);
				if (!Protection.allowsExplosion(level, middle)) {
					return "the ground there is protected";
				}
			}
		}
		for (PlacedSite site : Structures.sites()) {
			if (site.dimension.equals(level.dimension().identifier().toString()) && site.x < x + box[2] && x < site.x + site.width && site.z < z + box[3] && z < site.z + site.depth) {
				return "an old place stands there";
			}
		}
		for (Settlement settlement : Settlements.all()) {
			if (settlement.dimension.equals(level.dimension()) && off(city, plan, settlement.claim().x(), settlement.claim().z()) < settlement.claim().radius() + CLAIM_SPACE) {
				return "a settlement is too close";
			}
		}
		return null;
	}

	/** Says once to everybody who comes through the fence where they are. */
	private static void greet(ServerLevel level, City city) {
		if (city.levels == null) {
			return;
		}
		CityPlan.City plan = plan(city);
		for (ServerPlayer player : level.players()) {
			if (!player.isSpectator() && Math.abs(player.getX() - city.x) < GRID && off(city, plan, player.getX(), player.getZ()) == 0 && city.seen.add(player.getUUID().toString())) {
				STORE.markDirty();
				Sys.say(player, "Welcome to Campus " + (11 + Math.floorMod(city.seed, 78L)) + ". Staff on site: 0. Visitors sign in at the gate.");
			}
		}
	}

	// for admins and the finder

	/** Puts a city with a ring hall down in front of the admin, for testing. Its gate faces them. */
	private static int here(CommandSourceStack source) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
		ServerPlayer player = source.getPlayerOrException();
		if (works != null) {
			source.sendFailure(Component.literal("One is going up already."));
			return 0;
		}
		long seed = player.getRandom().nextLong();
		while (!CityPlan.hasHall(seed)) {
			seed++;
		}
		raise(player.level(), seed, player.getBlockX(), player.getBlockZ());
		source.sendSuccess(() -> Component.literal("A lab city is going up south of you."), true);
		return 1;
	}

	/** Orders a city whose gate is a little south of a spot, whatever stands there. It begins once its land is there. */
	static City raise(ServerLevel level, long seed, int x, int z) {
		City city = new City();
		city.key = "here," + x + "," + z;
		city.edition = EDITION;
		city.ordered = true;
		city.seed = seed;
		city.x = x;
		city.z = z + 40 - CityPlan.layout(seed).from();
		city.hall = CityPlan.hasHall(seed);
		STORE.get().cities.put(city.key, city);
		STORE.markDirty();
		return city;
	}

	/** Cities whose ring hall stands, for the finder. */
	static List<int[]> halls() {
		List<int[]> halls = new ArrayList<>();
		for (City city : STORE.get().cities.values()) {
			if (city.built && city.hall && city.door != null) {
				for (Door door : Doors.all()) {
					if (door.id.equals(city.door) && door.markers() != null) {
						halls.add(new int[] {(int) door.film().x, (int) door.film().z});
					}
				}
			}
		}
		return halls;
	}
}
