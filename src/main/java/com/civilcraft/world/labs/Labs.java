package com.civilcraft.world.labs;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.Perms;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.structure.Held;
import com.civilcraft.world.structure.PlacedSite;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.level.ChunkPos;
import org.jspecify.annotations.Nullable;

/**
 * The wrecked labs. Their places are worked out once from the seed ({@link LabRings}), moved off open sea, and kept. A lab goes up
 * when the chunk at its middle is first made, on new ground only, so nothing anybody built is touched, and its doorway and desk
 * come with it. One that finds no ground near its place, or whose place somebody saw before there were labs, moves on round its
 * ring, so that the finder never leads to an empty field.
 */
public final class Labs {
	public static final class Lab {
		public String key = "";
		public String spec = "";
		public int ring;
		public int x;
		public int z;
		public int rotation;
		/** Its middle chunk has been made since the labs were planned, so it may go up. */
		public boolean due;
		public boolean built;
		/** How often it has moved on round its ring. */
		public int moved;
		/** Nowhere it moved to would take it either. */
		public boolean gaveUp;
		public @Nullable String door;
	}

	static final class Data {
		long seed;
		Map<String, Lab> labs = new LinkedHashMap<>();
	}

	private static final JsonStore<Data> STORE = JsonStore.open("labs.json", Data.class, Data::new);
	/** How far round its ring a lab may be moved to find dry land, in steps. */
	private static final int SHIFTS = 24;
	private static final double SHIFT_ANGLE = Math.toRadians(2.5);
	/** Places close by it tries when its own spot will not take it. */
	private static final int[][] NUDGES = {{0, 0}, {32, 0}, {-32, 0}, {0, 32}, {0, -32}, {48, 48}, {-48, 48}, {48, -48}, {-48, -48}, {80, 0}, {-80, 0}, {0, 80}, {0, -80},
		{80, 40}, {-80, 40}, {80, -40}, {-80, -40}, {40, 80}, {-40, 80}, {40, -80}, {-40, -80}, {80, 80}, {-80, 80}, {80, -80}, {-80, -80}};
	/** How many of them it looks at in one go. */
	private static final int LOOKS = 4;
	/** Which of them have been refused, by lab, so that each is looked at once. */
	private static final Map<String, Set<Integer>> REFUSED = new HashMap<>();
	/** How far round its ring a lab moves on, in blocks, and how often. */
	private static final int MOVE = 480;
	private static final int MOVES = 12;

	private Labs() {
	}

	public static void init() {
		Doors.init();
		LabCities.init();
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			REFUSED.clear();
			plan(server.overworld());
			for (Lab lab : all()) {
				if (lab.gaveUp && lab.moved <= MOVES) {
					lab.gaveUp = false;
					move(server.overworld(), lab);
				}
			}
			Tasks.every(40, Labs::tick);
		});
		ServerChunkEvents.CHUNK_LOAD.register((level, chunk, generated) -> {
			if (level == level.getServer().overworld()) {
				seen(level, chunk.getPos(), generated);
			}
		});
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("cca")
			.then(Commands.literal("lab").requires(Perms.admin())
				.then(Commands.literal("list").executes(c -> list(c.getSource())))
				.then(Commands.literal("here")
					.then(Commands.argument("spec", StringArgument.word())
						.executes(c -> here(c.getSource(), StringArgument.getString(c, "spec"), 0))
						.then(Commands.argument("rotation", IntegerArgument.integer(0, 3))
							.executes(c -> here(c.getSource(), StringArgument.getString(c, "spec"), IntegerArgument.getInteger(c, "rotation")))))))));
	}

	public static List<Lab> all() {
		return List.copyOf(STORE.get().labs.values());
	}

	/** Works the places out the first time, or again for a new world. */
	private static void plan(ServerLevel overworld) {
		Data data = STORE.get();
		long seed = overworld.getSeed();
		if (data.seed == seed && !data.labs.isEmpty()) {
			return;
		}
		data.labs.clear();
		data.seed = seed;
		BlockPos centre = Capitol.center();
		for (LabRings.Spot spot : LabRings.spots(seed, centre.getX(), centre.getZ())) {
			Lab lab = new Lab();
			lab.key = spot.key();
			lab.spec = spot.spec();
			lab.ring = spot.ring();
			lab.rotation = spot.rotation();
			int[] dry = dry(overworld, centre, spot.x(), spot.z());
			lab.x = dry[0];
			lab.z = dry[1];
			data.labs.put(lab.key, lab);
		}
		STORE.markDirty();
	}

	/** The spot, or the nearest one round the same ring that is not open sea. */
	private static int[] dry(ServerLevel level, BlockPos centre, int x, int z) {
		for (int i = 0; i <= SHIFTS; i++) {
			int[] at = turned(centre, x, z, (i % 2 == 0 ? 1 : -1) * ((i + 1) / 2) * SHIFT_ANGLE);
			if (!sea(level, at[0], at[1])) {
				return at;
			}
		}
		return new int[] {x, z};
	}

	private static int[] turned(BlockPos centre, int x, int z, double angle) {
		double dx = x - centre.getX();
		double dz = z - centre.getZ();
		return new int[] {centre.getX() + (int) Math.round(dx * Math.cos(angle) - dz * Math.sin(angle)),
			centre.getZ() + (int) Math.round(dx * Math.sin(angle) + dz * Math.cos(angle))};
	}

	private static boolean sea(ServerLevel level, int x, int z) {
		try {
			return level.getChunkSource().getGenerator().getBiomeSource().createUncachedResolver(level.getChunkSource().randomState())
				.getNoiseBiome(x >> 2, 16, z >> 2).is(BiomeTags.IS_OCEAN);
		} catch (RuntimeException e) {
			return false;
		}
	}

	/** The middle of a lab's place is there: on new land the lab is due, and from land older than the labs it moves on. */
	private static void seen(ServerLevel level, ChunkPos chunk, boolean fresh) {
		for (Lab lab : STORE.get().labs.values()) {
			if (lab.due || lab.built || lab.gaveUp || lab.x >> 4 != chunk.x() || lab.z >> 4 != chunk.z()) {
				continue;
			}
			if (fresh) {
				lab.due = true;
				STORE.markDirty();
			} else {
				move(level, lab);
			}
		}
	}

	/** Takes a lab some way round its ring, past any sea. */
	private static void move(ServerLevel level, Lab lab) {
		BlockPos centre = Capitol.center();
		double step = MOVE / Math.max(MOVE, Math.hypot(lab.x - centre.getX(), lab.z - centre.getZ()));
		int[] from = {lab.x, lab.z};
		REFUSED.remove(lab.key);
		lab.due = false;
		do {
			int[] at = turned(centre, lab.x, lab.z, step);
			lab.x = at[0];
			lab.z = at[1];
			lab.moved++;
		} while (lab.moved <= MOVES && sea(level, lab.x, lab.z));
		lab.gaveUp = lab.moved > MOVES;
		STORE.markDirty();
		if (lab.gaveUp) {
			CivilCraft.LOGGER.warn("Wrecked lab {} found no ground anywhere on its ring", lab.key);
		} else {
			CivilCraft.LOGGER.info("Wrecked lab {} moves on from {} {} to {} {}", lab.key, from[0], from[1], lab.x, lab.z);
		}
	}

	private static void tick() {
		ServerLevel level = Tasks.server().overworld();
		for (Lab lab : STORE.get().labs.values()) {
			if (lab.built || lab.gaveUp) {
				continue;
			}
			// Its land is made before anybody can see it, and the places close by with it.
			if (Held.due(level.players(), lab.x, lab.z, 40)) {
				Held.ask(level, lab.x, lab.z, 128, 100);
			}
			if (lab.due && Held.loaded(level, lab.x, lab.z, 48)) {
				raise(level, lab);
			}
		}
	}

	private static void raise(ServerLevel level, Lab lab) {
		StructureSpec spec = StructureSpec.load(lab.spec);
		if (spec == null) {
			lab.gaveUp = true;
			return;
		}
		Set<Integer> refused = REFUSED.computeIfAbsent(lab.key, key -> new HashSet<>());
		int looks = 0;
		for (int i = 0; i < NUDGES.length; i++) {
			int x = lab.x + NUDGES[i][0];
			int z = lab.z + NUDGES[i][1];
			// What is not loaded waits for somebody to come nearer.
			if (refused.contains(i) || !Held.loaded(level, x, z, 44)) {
				continue;
			}
			if (looks++ == LOOKS) {
				return;
			}
			PlacedSite site = Placer.placeBanked(level, spec, lab.rotation, x, z, placed -> {
				Door door = Doors.place(level, lab.spec, placed.x, placed.y, placed.z, placed.rotation, null);
				lab.door = door == null ? null : door.id;
				STORE.markDirty();
			});
			if (site != null) {
				lab.built = true;
				lab.x = x;
				lab.z = z;
				STORE.markDirty();
				REFUSED.remove(lab.key);
				CivilCraft.LOGGER.info("Wrecked lab {} went up at {} {}", lab.key, x, z);
				return;
			}
			refused.add(i);
		}
		if (refused.size() == NUDGES.length) {
			move(level, lab);
		}
	}

	// admin

	private static int list(CommandSourceStack source) {
		for (Lab lab : STORE.get().labs.values()) {
			String state = lab.built ? "standing" : lab.gaveUp ? "no ground" : lab.due ? "due" : "not reached";
			source.sendSuccess(() -> Component.literal("Lab " + lab.key + " (" + lab.spec + ") at " + lab.x + " " + lab.z + ", " + state), false);
		}
		for (Door door : Doors.all().stream().filter(each -> each.markers() != null).toList()) {
			source.sendSuccess(() -> Component.literal("Doorway " + door.id + " in " + door.dimension + " at " + (int) door.film().x + " " + (int) door.film().y + " "
				+ (int) door.film().z + (door.started ? ", started" : "") + (door.dialled != null ? ", dialled " + door.dialled : "")), false);
		}
		return 1;
	}

	/** Puts a lab or a ring hall down here with its doorway, for testing. */
	private static int here(CommandSourceStack source, String id, int rotation) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
		ServerPlayer player = source.getPlayerOrException();
		StructureSpec spec = StructureSpec.load(id);
		if (spec == null || spec.markers() == null) {
			source.sendFailure(Component.literal(id + " is not a spec with a doorway in it."));
			return 0;
		}
		ServerLevel level = player.level();
		PlacedSite site = Placer.placeBanked(level, spec, rotation, player.getBlockX(), player.getBlockZ(),
			placed -> Doors.place(level, id, placed.x, placed.y, placed.z, placed.rotation, null));
		if (site == null) {
			source.sendFailure(Component.literal(id + " will not stand here. The log says why."));
			return 0;
		}
		source.sendSuccess(() -> Component.literal(id + " is going up here."), true);
		return 1;
	}
}
