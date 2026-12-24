package com.civilcraft.test;

import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Ledges;
import com.civilcraft.world.copies.Posts;
import com.civilcraft.world.copies.Views;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * Walks into the copies and checks and photographs each: the land from the ground and from above, the nearest structure, what
 * lives there and the boss in its place. Run with {@code -Ptests=copies}; the environment variable {@code CC_COPIES} picks some
 * of them by label or old number, with commas. With {@code -Ptests=places} it goes to one of every kind of structure in them
 * and photographs each from above and from the ground.
 */
public class CopiesTest implements FabricClientGameTest {
	/** The copies are prepared behind everybody's back while the server starts. A visit that early may have to wait for its own. */
	private static final double PREPARING = 90, LONGEST_EARLY = 45, LONGEST = 10;

	private long opened;

	@Override
	public void runTest(ClientGameTestContext context) {
		boolean places = TestClient.selected("places");
		if (!places && !TestClient.selected("copies")) return;
		TestClient.quiet(context);
		String chosen = System.getenv("CC_COPIES");
		Set<String> wanted = chosen == null || chosen.isBlank() ? null : Set.of(chosen.split(","));
		List<String> failures = new ArrayList<>();

		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false)
			.adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			TestServerContext server = world.getServer();
			opened = System.nanoTime();
			TestClient.rest(context);
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set noon");
			for (Copy copy : Copies.all()) {
				if (wanted == null || wanted.contains(copy.label) || wanted.contains(copy.files())) {
					try {
						if (places) {
							places(context, world, server, copy, failures);
						} else {
							visit(context, world, server, copy, failures);
						}
					} catch (RuntimeException | AssertionError error) {
						failures.add(copy.label + ": " + error);
					}
					// Said at once as well, since a long run may be cut off before its end.
					failures.stream().filter(failure -> failure.startsWith(copy.label + ":")).forEach(failure -> System.out.println("[copies] FAILED " + failure));
				}
			}
		}
		if (!failures.isEmpty()) {
			throw new AssertionError(String.join("\n", failures));
		}
	}

	private static void places(ClientGameTestContext context, TestSingleplayerContext world, TestServerContext server, Copy copy, List<String> failures) {
		TestClient.hud(context, false);
		server.runCommand("gamemode spectator @a");
		server.runCommand("execute as @a run cca copy go \"" + copy.label + "\"");
		context.waitTicks(60);
		TestClient.rest(context);
		Map<String, CopySites.Placed> each = server.computeOnServer(s -> {
			CopySites sites = CopyWorlds.sites(copy);
			Map<String, CopySites.Placed> first = new java.util.TreeMap<>();
			for (CopySites.Placed place : sites.near(sites.arrival().getX(), sites.arrival().getZ(), 2600)) {
				first.putIfAbsent(place.name().toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+", "_"), place);
			}
			return first;
		});
		System.out.println("[places] " + copy.label + " " + each.keySet());
		if (each.size() < copy.sites().size()) {
			failures.add(copy.label + ": only " + each.keySet() + " of " + copy.sites().size() + " kinds of structure stand near the way in");
		}
		each.forEach((key, place) -> {
			server.runCommand(String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %d %d %d", copy.path(), place.middleX(), place.y() + place.spec().sizeY() + 10, place.middleZ()));
			context.waitTicks(40);
			TestClient.rest(context);
			System.out.println("[places] " + copy.label + " " + key + ": " + server.computeOnServer(s -> Ledges.of(CopyWorlds.level(copy), place)));
			for (boolean high : new boolean[] {true, false}) {
				double[] from = server.computeOnServer(s -> Views.of(CopyWorlds.level(copy), place, high));
				server.runCommand(String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %.2f %.2f %.2f %.1f %.1f", copy.path(), from[0], from[1], from[2], from[3], from[4]));
				context.waitTicks(30);
				TestClient.rest(context);
				context.takeScreenshot("place-" + copy.label + "-" + key + (high ? "-a" : "-b"));
			}
			if (!place.guards().isEmpty()) {
				// Its people only come out for somebody who is no spectator.
				server.runCommand("gamemode creative @a");
				context.waitTicks(45);
				String people = server.computeOnServer(s -> Posts.of(CopyWorlds.level(copy), place));
				server.runCommand("gamemode spectator @a");
				System.out.println("[places] " + copy.label + " " + key + ": " + people);
			}
		});
	}

	private void visit(ClientGameTestContext context, TestSingleplayerContext world, TestServerContext server, Copy copy, List<String> failures) {
		String name = "copy-" + copy.label.replace('.', '_');
		server.runCommand("gamemode spectator @a");
		long start = System.nanoTime();
		server.runCommand("execute as @a run cca copy go \"" + copy.label + "\"");
		for (int waited = 0; waited < 600 && !server.computeOnServer(s -> s.getPlayerList().getPlayers().stream().allMatch(player -> Copies.of(player.level()) == copy)); waited += 5) {
			context.waitTicks(5);
		}
		double inside = (System.nanoTime() - start) / 1e9;
		context.waitTicks(60);
		TestClient.rest(context);
		double seconds = (System.nanoTime() - start) / 1e9;
		context.takeScreenshot(name + "-1-arrival");
		System.out.println("[copies] " + copy.label + " on the way in " + server.computeOnServer(CopiesTest::ticks));
		String report = server.computeOnServer(s -> measure(copy, failures));
		System.out.printf(Locale.ROOT, "[copies] %s %s inside after %.1f s, drawn after %.1f s, %s%n", copy.label, copy.name, inside, seconds, report);
		// Later on it takes one to three seconds.
		if (inside > ((start - opened) / 1e9 < PREPARING ? LONGEST_EARLY : LONGEST)) {
			failures.add(String.format(Locale.ROOT, "%s: it took %.1f s to get in", copy.label, inside));
		}
		server.runCommand("execute as @a at @s run tp @s ~ ~45 ~-60 20 30");
		context.waitTicks(40);
		TestClient.rest(context);
		context.takeScreenshot(name + "-2-above");
		int[] site = server.computeOnServer(s -> {
			CopySites sites = CopyWorlds.sites(copy);
			return sites.near(sites.arrival().getX(), sites.arrival().getZ(), 900).stream().filter(each -> each != sites.bossPlace())
				.map(each -> new int[] {each.middleX(), each.y(), each.middleZ(), Math.max(each.width(), each.depth()), each.spec().sizeY()}).findFirst().orElse(null);
		});
		if (site == null) {
			if (!copy.sites().isEmpty()) {
				failures.add(copy.label + ": no structure within 900 blocks of the tunnel");
			}
		} else {
			look(context, world, server, copy, site);
			context.takeScreenshot(name + "-3-site");
		}
		int[] lair = server.computeOnServer(s -> {
			CopySites.Placed place = CopyWorlds.sites(copy).bossPlace();
			return place == null ? null : new int[] {place.middleX(), place.y(), place.middleZ(), Math.max(place.width(), place.depth()), place.spec().sizeY()};
		});
		if (lair != null) {
			look(context, world, server, copy, lair);
			context.takeScreenshot(name + "-4-lair");
			server.runCommand("execute as @a run cca copy boss \"" + copy.label + "\"");
			server.runCommand("gamemode survival @a");
			server.runCommand("effect give @a minecraft:resistance 3000 4 true");
			context.waitTicks(200);
			server.runCommand("gamemode spectator @a");
			server.runCommand("execute as @a at @s run tp @s ~ ~5 ~-12 0 22");
			context.waitTicks(10);
			context.takeScreenshot(name + "-5-boss");
			boolean fighting = server.computeOnServer(s -> !BossFight.active().isEmpty());
			if (!fighting) {
				failures.add(copy.label + ": nothing woke in the boss's place");
			}
			server.runCommand("cca boss stop");
		}
		server.runCommand("execute as @a run cca copy go \"" + copy.label + "\"");
		context.waitTicks(10);
		server.runCommand(server.computeOnServer(s -> {
			BlockPos open = open(CopyWorlds.level(copy), CopyWorlds.sites(copy).arrival());
			return String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %d %d %d", copy.path(), open.getX(), open.getY(), open.getZ());
		}));
		server.runCommand("gamerule spawn_mobs true");
		// The owner tests in creative, so something has to be living here for somebody in creative too.
		server.runCommand("gamemode creative @a");
		context.waitTicks(160);
		int seen = server.computeOnServer(s -> {
			int locals = 0;
			for (net.minecraft.world.entity.Entity each : CopyWorlds.level(copy).getAllEntities()) {
				locals += each.entityTags().contains("cc_copy_local") ? 1 : 0;
			}
			return locals;
		});
		System.out.println("[copies] " + copy.label + " shows " + seen + " of its own to somebody in creative");
		if (!copy.locals().isEmpty() && seen == 0) {
			failures.add(copy.label + ": nothing of its own came near somebody in creative");
		}
		server.runCommand("gamemode survival @a");
		context.waitTicks(160);
		server.runCommand("execute as @a run cca copy hunt");
		context.waitTicks(40);
		int[] living = server.computeOnServer(s -> {
			ServerLevel level = CopyWorlds.level(copy);
			int locals = 0, hunters = 0;
			for (net.minecraft.world.entity.Entity each : level.getAllEntities()) {
				locals += each.entityTags().contains("cc_copy_local") ? 1 : 0;
				hunters += each.entityTags().contains("cc_copy_hunter") ? 1 : 0;
			}
			return new int[] {locals - hunters, hunters};
		});
		System.out.println("[copies] " + copy.label + " has " + living[0] + " of its own near and " + living[1] + " hunting");
		System.out.println("[copies] " + copy.label + " " + server.computeOnServer(CopiesTest::ticks));
		if (!copy.locals().isEmpty() && living[0] == 0) {
			failures.add(copy.label + ": nothing of its own came near in ten seconds");
		}
		if (copy.hunter() != null && living[1] == 0) {
			failures.add(copy.label + ": its hunter did not come");
		}
		server.runCommand("gamemode spectator @a");
		server.runCommand("execute as @a at @s run tp @s ~ ~9 ~-16 0 28");
		context.waitTicks(10);
		context.takeScreenshot(name + "-6-locals");
		server.runCommand("gamerule spawn_mobs false");
		server.runCommand("kill @e[type=!minecraft:player]");
	}

	/** Dry ground a little way off with nothing over it, or the way in itself where there is none. */
	private static BlockPos open(ServerLevel level, BlockPos in) {
		for (int out = 40; out <= 100; out += 20) {
			for (int turn = 0; turn < 8; turn++) {
				int x = in.getX() + (int) (out * Math.cos(turn * Math.PI / 4)), z = in.getZ() + (int) (out * Math.sin(turn * Math.PI / 4));
				level.getChunk(x >> 4, z >> 4);
				int top = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z), floor = level.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z);
				if (top - floor <= 1 && floor > level.getMinY() + 8 && Math.abs(floor - in.getY()) < 24) {
					return new BlockPos(x, floor, z);
				}
			}
		}
		return in;
	}

	/** How long the server's last hundred ticks took. */
	private static String ticks(net.minecraft.server.MinecraftServer server) {
		long[] each = server.getTickTimesNanos().clone();
		java.util.Arrays.sort(each);
		return String.format(Locale.ROOT, "ticks take %.1f ms, the longest %.1f ms", server.getAverageTickTimeNanos() / 1e6, each[each.length - 1] / 1e6);
	}

	private static void look(ClientGameTestContext context, TestSingleplayerContext world, TestServerContext server, Copy copy, int[] at) {
		int back = (int) (at[3] * 0.8) + 8;
		server.runCommand(String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %d %d %d %d %d", copy.path(), at[0] - back, at[1] + at[4] / 2 + back * 2 / 3, at[2] - back, -45, 32));
		context.waitTicks(40);
		TestClient.rest(context);
	}

	/** Adds up the blocks round a place, and the ores among them once more. */
	private static void count(ServerLevel level, int atX, int atZ, int wide, int low, int high, Map<String, Integer> blocks, Map<String, Integer> ores) {
		BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
		for (int x = atX - wide; x < atX + wide; x++) {
			for (int z = atZ - wide; z < atZ + wide; z++) {
				for (int y = low; y <= high; y++) {
					String block = BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos.set(x, y, z)).getBlock()).getPath();
					if (block.equals("air")) {
						continue;
					}
					blocks.merge(block, 1, Integer::sum);
					if (block.endsWith("_ore")) {
						ores.merge(block, 1, Integer::sum);
					}
				}
			}
		}
	}

	/** Counts what there is round the way in and notes what is missing. */
	private static String measure(Copy copy, List<String> failures) {
		ServerLevel level = CopyWorlds.level(copy);
		CopySites sites = CopyWorlds.sites(copy);
		BlockPos at = sites.arrival();
		Set<String> biomes = new HashSet<>();
		for (int dx = -600; dx <= 600; dx += 60) {
			for (int dz = -600; dz <= 600; dz += 60) {
				if (dx * dx + dz * dz <= 600 * 600) {
					biomes.add(level.getChunkSource().getGenerator().getBiomeSource().createUncachedResolver(level.getChunkSource().randomState())
						.getNoiseBiome(at.getX() + dx >> 2, at.getY() >> 2, at.getZ() + dz >> 2).getRegisteredName());
				}
			}
		}
		// Ores keep out of a great piece, so where the way in stands on one they are looked for by the nearest structure off it.
		BlockPos dig = !com.civilcraft.world.copies.piece.SetPiece.anyCovers(sites.pieces(), at.getX(), at.getZ()) ? at
			: sites.near(at.getX(), at.getZ(), 900).stream().map(each -> new BlockPos(each.middleX(), each.y(), each.middleZ()))
				.filter(each -> !com.civilcraft.world.copies.piece.SetPiece.anyMeets(sites.pieces(), each.getX() - 40, each.getZ() - 40, each.getX() + 40, each.getZ() + 40, 0))
				.findFirst().orElse(at);
		Map<String, Integer> ores = new HashMap<>();
		Map<String, Integer> blocks = new HashMap<>();
		count(level, dig.getX(), dig.getZ(), 40, level.getMinY(), level.getMaxY(), blocks, ores);
		// Some copies keep their better ore up in the great piece, so what is missing down here is looked for along the way through it.
		if (copy.ores().stream().anyMatch(ore -> !ores.containsKey(ore.blockId())) && !sites.pieces().isEmpty()) {
			for (BlockPos on : sites.pieces().getFirst().zones().values()) {
				count(level, on.getX(), on.getZ(), 40, on.getY() - 40, on.getY() + 40, new HashMap<>(), ores);
			}
		}
		if (biomes.size() < 3 && !copy.uncounted()) {
			failures.add(copy.label + ": only " + biomes + " within 600 blocks of the tunnel");
		}
		for (Copy.Ore ore : copy.ores()) {
			if (!ores.containsKey(ore.blockId())) {
				failures.add(copy.label + ": no " + ore.blockId() + " near the tunnel");
			}
		}
		ores.keySet().removeIf(id -> copy.ores().stream().noneMatch(ore -> ore.blockId().equals(id)));
		List<String> common = blocks.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(7).map(e -> e.getKey() + " " + e.getValue()).toList();
		return biomes.size() + " biomes " + biomes + ", ore " + ores + ", mostly " + common + ", tunnel at " + at.toShortString();
	}
}
