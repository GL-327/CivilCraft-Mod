package com.civilcraft.world.structure;

import com.civilcraft.test.TestClient;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.Ledges;
import com.civilcraft.world.copies.Views;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.TreeMap;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Stands every kind of old place of the server world on real land, photographs it from above and from the ground and puts the land back.
 * Before that it counts how often each kind finds ground, and at the end it lets the game look for ground by itself. {@code -Ptests=sites}
 * runs it and the environment variable {@code CC_COPIES} picks kinds by id, with commas.
 */
public class OldPlacesTest implements FabricClientGameTest {
	private static final int AREAS = 3;
	private static final int TRIES = 80;
	/** Chunks made on every side of the middle of an area. */
	private static final int RADIUS = 8;

	private record Stand(PlacedSite site, CopySites.Placed placed, BlockState[] before) {
	}

	private final List<String> failures = new ArrayList<>();
	private ClientGameTestContext context;
	private TestSingleplayerContext world;
	private TestServerContext server;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("sites")) return;
		TestClient.quiet(context);
		this.context = context;
		String chosen = System.getenv("CC_COPIES");
		Set<String> wanted = chosen == null || chosen.isBlank() ? null : Set.of(chosen.split(","));
		try (TestSingleplayerContext made = context.worldBuilder().setUseConsistentSettings(false).adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			world = made;
			server = made.getServer();
			TestClient.rest(context);
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set 4000");
			server.runCommand("gamemode spectator @a");
			TestClient.hud(context, false);
			List<Sites.Site> kinds = Sites.all().stream().filter(kind -> kind.wild() && (wanted == null || wanted.contains(kind.id()))).toList();
			Map<String, int[]> found = new TreeMap<>();
			for (int area = 0; area < AREAS; area++) {
				BlockPos middle = middle(area);
				ready(middle);
				count(area, middle, kinds, found);
				for (int i = area; i < kinds.size(); i += AREAS) {
					visit(kinds.get(i), middle);
				}
			}
			found.forEach((id, spots) -> {
				System.out.printf(Locale.ROOT, "[sites] %s finds ground in %d of %d spots, by area %d %d %d%n", id, spots[0] + spots[1] + spots[2], AREAS * TRIES, spots[0], spots[1], spots[2]);
				if (spots[0] + spots[1] + spots[2] == 0) {
					failures.add(id + " fits nowhere");
				}
			});
			if (wanted == null) {
				alone();
			}
		}
		if (!failures.isEmpty()) {
			throw new AssertionError("sites: " + String.join(" / ", failures));
		}
	}

	private BlockPos middle(int area) {
		return server.computeOnServer(s -> {
			BlockPos capitol = Capitol.center();
			double angle = 0.4 + area * Math.PI * 2 / AREAS;
			return new BlockPos(capitol.getX() + (int) (Math.cos(angle) * 1900), 160, capitol.getZ() + (int) (Math.sin(angle) * 1900));
		});
	}

	/** Goes there and has the land round it made. */
	private void ready(BlockPos middle) {
		server.runCommand("tp @a " + middle.getX() + " " + middle.getY() + " " + middle.getZ());
		server.runOnServer(s -> around(middle, (x, z) -> s.overworld().setChunkForced(x, z, true)));
		boolean there = false;
		for (int waited = 0; waited < 6000 && !there; waited += 20) {
			context.waitTicks(20);
			there = server.computeOnServer(s -> {
				int[] missing = {0};
				around(middle, (x, z) -> missing[0] += s.overworld().getChunkSource().getChunkNow(x, z) == null ? 1 : 0);
				return missing[0] == 0;
			});
		}
		if (!there) {
			failures.add("the land round " + middle.toShortString() + " was not made in time");
		}
	}

	private interface Chunk {
		void at(int x, int z);
	}

	private static void around(BlockPos middle, Chunk each) {
		for (int x = -RADIUS; x <= RADIUS; x++) {
			for (int z = -RADIUS; z <= RADIUS; z++) {
				each.at((middle.getX() >> 4) + x, (middle.getZ() >> 4) + z);
			}
		}
	}

	/** Tries many spots for each kind and says what stood in the way. */
	private void count(int area, BlockPos middle, List<Sites.Site> kinds, Map<String, int[]> found) {
		String biome = server.computeOnServer(s -> s.overworld().getBiome(middle).getRegisteredName());
		Map<String, Integer> reasons = new TreeMap<>();
		for (Sites.Site kind : kinds) {
			int fits = server.computeOnServer(s -> {
				Random random = new Random(kind.id().hashCode() * 31L + area);
				int good = 0;
				for (int i = 0; i < TRIES; i++) {
					Placer.Check check = Placer.check(s.overworld(), StructureSpec.load(kind.id()), random.nextInt(4), middle.getX() + random.nextInt(-80, 81), middle.getZ() + random.nextInt(-80, 81), false);
					good += check.plan() == null ? 0 : 1;
					reasons.merge(check.plan() == null ? check.refusal() : "It fits.", 1, Integer::sum);
				}
				return good;
			});
			found.computeIfAbsent(kind.id(), id -> new int[AREAS])[area] = fits;
			context.waitTicks(1);
		}
		System.out.println("[sites] area " + area + " at " + middle.toShortString() + ", " + biome + ": " + reasons);
	}

	private void visit(Sites.Site kind, BlockPos middle) {
		Stand stand = server.computeOnServer(s -> {
			ServerLevel level = s.overworld();
			StructureSpec spec = StructureSpec.load(kind.id());
			Random random = new Random(kind.id().hashCode());
			for (int i = 0; i < 400; i++) {
				Placer.Plan plan = Placer.check(level, spec, random.nextInt(4), middle.getX() + random.nextInt(-80, 81), middle.getZ() + random.nextInt(-80, 81), false).plan();
				if (plan != null) {
					BlockState[] before = cells(level, plan.x(), plan.z(), plan.width(), plan.depth(), plan.base(), plan.spec().sizeY());
					PlacedSite site = Placer.place(plan, true, null);
					return new Stand(site, new CopySites.Placed(kind.id(), kind.name(), spec, plan.x(), plan.base(), plan.z(), plan.rotation(), 0, List.of()), before);
				}
			}
			return null;
		});
		if (stand == null) {
			System.out.println("[sites] " + kind.id() + " found no ground in its area, so there is no picture of it");
			return;
		}
		CopySites.Placed placed = stand.placed;
		server.runCommand("tp @a " + placed.middleX() + " " + (placed.y() + placed.spec().sizeY() + 10) + " " + placed.middleZ());
		context.waitTicks(20);
		TestClient.rest(context);
		System.out.println("[sites] " + kind.id() + " at " + placed.middleX() + " " + placed.y() + " " + placed.middleZ() + ": " + server.computeOnServer(s -> Ledges.of(s.overworld(), placed)));
		for (boolean high : new boolean[] {true, false}) {
			double[] from = server.computeOnServer(s -> Views.of(s.overworld(), placed, high));
			server.runCommand(String.format(Locale.ROOT, "tp @a %.2f %.2f %.2f %.1f %.1f", from[0], from[1], from[2], from[3], from[4]));
			context.waitTicks(25);
			TestClient.rest(context);
			context.takeScreenshot("site-" + kind.id() + (high ? "-a" : "-b"));
		}
		String left = server.computeOnServer(s -> {
			Placer.restore(s.overworld(), stand.site, true);
			return differences(stand.before, cells(s.overworld(), stand.site.x, stand.site.z, stand.site.width, stand.site.depth, stand.site.y, placed.spec().sizeY()), stand.site);
		});
		if (left != null) {
			System.out.println("[sites] the land under " + kind.id() + " is not quite as it was: " + left);
		}
	}

	/** Lets the game find ground for a new place by itself and build one anew where an old one stood. */
	private void alone() {
		BlockPos middle = middle(0);
		server.runCommand("tp @a " + middle.getX() + " " + middle.getY() + " " + middle.getZ());
		server.runCommand("gamemode creative @a");
		server.runCommand("execute as @a at @s run spreadplayers ~ ~ 0 8 false @s");
		context.waitTicks(20);
		int[] ran = {0, 0};
		for (int round = 0; round < 6 && ran[0] == 0; round++) {
			server.runOnServer(s -> Scout.near(s.overworld(), s.getPlayerList().getPlayers(), () -> ran[0]++, () -> ran[1]++));
			finish("a new place");
		}
		System.out.println("[sites] the game found ground for " + ran[0] + " and gave up on " + ran[1] + " pieces of land");
		if (ran[0] == 0) {
			failures.add("the game found no ground in six pieces of land");
			return;
		}
		String renewed = server.computeOnServer(s -> {
			PlacedSite site = Structures.sites().getLast();
			site.edition = 0;
			s.getPlayerList().getPlayers().forEach(player -> player.teleportTo(site.centreX() + 400, 200, site.centreZ()));
			PlacedSite old = Scout.outdated(s.overworld(), s.getPlayerList().getPlayers());
			if (old != site) {
				return "the old place is not found: " + old;
			}
			Scout.renew(s.overworld(), old);
			return null;
		});
		if (renewed != null) {
			failures.add(renewed);
			return;
		}
		finish("an old place");
		String after = server.computeOnServer(s -> Structures.sites().size() + " sites, the last one a " + Structures.sites().getLast().spec + " of edition " + Structures.sites().getLast().edition);
		System.out.println("[sites] after building an old one anew: " + after);
		if (!server.computeOnServer(s -> Structures.sites().stream().allMatch(site -> site.edition == Structures.EDITION) && !Structures.sites().isEmpty())) {
			failures.add("the old place was not built anew: " + after);
		}
	}

	private void finish(String what) {
		for (int waited = 0; waited < 2400; waited += 10) {
			context.waitTicks(10);
			if (!server.computeOnServer(s -> Scout.busy())) {
				return;
			}
		}
		failures.add("the search for " + what + " did not end");
	}

	/** Every block a place and the land worked round it may have touched. */
	private static BlockState[] cells(ServerLevel level, int x, int z, int width, int depth, int base, int tall) {
		int round = Placer.BANK + 2, next = 0;
		BlockState[] cells = new BlockState[(tall + 23) * (width + 2 * round) * (depth + 2 * round)];
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int y = base - 20; y <= base + tall + 2; y++) {
			for (int dx = -round; dx < width + round; dx++) {
				for (int dz = -round; dz < depth + round; dz++) {
					cells[next++] = level.getBlockState(at.set(x + dx, y, z + dz));
				}
			}
		}
		return cells;
	}

	/** What is no longer the same, the commonest first, or null. What grows or flows by itself does not count. */
	private static String differences(BlockState[] before, BlockState[] after, PlacedSite site) {
		Map<String, Integer> kinds = new TreeMap<>();
		Map<String, String> first = new TreeMap<>();
		int round = Placer.BANK + 2, deep = site.depth + 2 * round, layer = (site.width + 2 * round) * deep;
		for (int i = 0; i < before.length; i++) {
			if (before[i] != after[i]) {
				String key = before[i] + " -> " + after[i];
				kinds.merge(key, 1, Integer::sum);
				first.putIfAbsent(key, (site.x + i % layer / deep - round) + " " + (site.y - 20 + i / layer) + " " + (site.z + i % deep - round));
			}
		}
		return kinds.isEmpty() ? null : kinds.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(6)
			.map(each -> each.getValue() + " x " + each.getKey() + " (at " + first.get(each.getKey()) + ")").collect(java.util.stream.Collectors.joining("; "));
	}
}
