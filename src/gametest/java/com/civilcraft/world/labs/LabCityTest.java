package com.civilcraft.world.labs;

import com.civilcraft.test.TestClient;
import com.civilcraft.world.capitol.Capitol;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * Goes looking for lab cities the way a player would: flies towards a square that holds one, lets the game find its ground and put it up,
 * and photographs it. One with the ring hall and one without. {@code -Ptests=labcity} runs it.
 */
public final class LabCityTest implements FabricClientGameTest {
	private final List<String> failures = new ArrayList<>();
	private ClientGameTestContext context;
	private TestSingleplayerContext world;
	private TestServerContext server;
	private int sight = 16;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("labcity")) return;
		TestClient.quiet(context);
		this.context = context;
		String seed = System.getenv("CC_COPIES");
		try (TestSingleplayerContext made = context.worldBuilder().setUseConsistentSettings(false)
			.adjustSettings(settings -> settings.setSeed(seed == null || seed.isBlank() ? "civilcraft-bot" : seed)).create()) {
			world = made;
			server = made.getServer();
			drawn(2400);
			TestClient.sight(context, 16);
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set 3500");
			server.runCommand("gamemode creative @a");
			server.runCommand("effect give @a minecraft:slow_falling infinite 0 true");
			TestClient.hud(context, false);
			for (boolean hall : new boolean[] {true, false}) {
				visit(hall);
			}
		}
		if (!failures.isEmpty()) {
			throw new AssertionError("labcity: " + String.join(" / ", failures));
		}
	}

	private void visit(boolean hall) {
		String what = hall ? "hall" : "crater";
		LabCities.City city = null;
		for (int tries = 0; tries < 5 && city == null; tries++) {
			city = find(hall, tries);
		}
		if (city == null) {
			failures.add("no city with a " + what + " found ground in five squares");
			return;
		}
		String key = city.key;
		CityPlan.City plan = CityPlan.layout(city.seed);
		// From far enough away that the land is made and the city goes up unseen.
		int turn = city.turn;
		double[] from = out(city, 0, plan.from() - 330);
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f 220 %.1f", from[0], from[1]));
		long began = System.nanoTime();
		long[] slowest = {0};
		boolean stands = false;
		String last = "";
		for (int waited = 0; waited < 6000 && !stands; waited += 5) {
			context.waitTicks(5);
			String now = server.computeOnServer(s -> {
				LabCities.City each = city(key);
				slowest[0] = Math.max(slowest[0], java.util.Arrays.stream(s.getTickTimesNanos()).max().orElse(0));
				return each.built ? "built" : each.gaveUp ? "gave up" : "at " + each.x + " " + each.z + " stage " + each.stage + " piece " + each.next;
			});
			if (!now.equals(last)) {
				System.out.printf(Locale.ROOT, "[labcity] %s %s after %.1f s, slowest tick %.0f ms%n", key, now, (System.nanoTime() - began) / 1e9, slowest[0] / 1e6);
				last = now;
				slowest[0] = 0;
			}
			stands = now.equals("built");
			if (now.equals("gave up")) {
				break;
			}
		}
		if (!stands) {
			failures.add("the city of " + key + " never stood: " + last);
			return;
		}
		city = server.computeOnServer(s -> city(key));
		System.out.println("[labcity] " + key + " stands at " + city.x + " " + city.z + " turned " + turn + " on " + java.util.Arrays.toString(city.levels) + ", door " + city.door);
		if (hall && city.door == null) {
			failures.add("the ring hall of " + key + " has no doorway");
		}
		int half = (plan.to() - plan.from()) / 2;
		server.runCommand("gamemode spectator @a");
		// The land comes to the client from the middle out, so it waits over the middle of the city until all of it is there.
		server.runCommand("tp @a " + city.x + " 190 " + city.z);
		context.waitTicks(40);
		drawn(2400);
		look(city, plan, 0, plan.from() - 70, 38, 0, 0, 6, what + "-a-coming");
		look(city, plan, 0, plan.from() - 22, 3, 0, 0, 10, what + "-b-gate");
		// A city is 500 long, so the views from above need more land than the ones in the street.
		sight(32);
		look(city, plan, -170, plan.from() - 20, 130, 0, -half / 4, 0, what + "-c-above");
		look(city, plan, 170, plan.to() + 20, 130, 0, half / 4, 0, what + "-d-above");
		look(city, plan, 230, 0, 120, 0, 0, 0, what + "-e-side");
		sight(16);
		look(city, plan, 0, plan.avenueFrom() + 2, 3, 0, half, 6, what + "-f-avenue");
		look(city, plan, 3, plan.avenueTo() - 70, 3, 0, plan.to(), 14, what + "-g-end");
		look(city, plan, -22, plan.terraces().get(1).to() + 4, 5, 20, plan.terraces().get(1).to() + 6, 1, what + "-h-slope");
		look(city, plan, CityPlan.FENCE + 30, plan.terraces().get(2).from(), 9, CityPlan.FENCE, plan.terraces().get(2).from() - 20, 2, what + "-i-fence");
		look(city, plan, -CityPlan.FENCE - 60, plan.from() - 30, 16, -CityPlan.FENCE, plan.from() + 12, 12, what + "-j-corner");
		look(city, plan, 5, plan.terraces().get(1).from() + 6, 3, -8, plan.terraces().get(1).from() + 44, 2, what + "-k-street");
		CityPlan.Terrace end = plan.terraces().getLast();
		look(city, plan, 0, end.from() - 16, 12, 0, end.from() + 34, 6, what + "-l-end");
		// Turning the camera inside the city: somebody on foot sees no hole in the ground and nothing that hangs in the air.
		server.runCommand("gamemode creative @a");
	}

	/** How many chunks the camera sees. The land of a wide view is waited for here, over the middle of what is there already. */
	private void sight(int chunks) {
		sight = chunks;
		TestClient.sight(context, chunks);
		context.waitTicks(20);
		drawn(sight > 16 ? 3600 : 200);
	}

	/**
	 * Waits until the land round the camera is there and drawn, for this many ticks at most, and goes on either way. The corners of a wide
	 * view never come, so nearly all of it is enough.
	 */
	private void drawn(int most) {
		int reach = Math.min(sight, 22) - 2, all = (2 * reach + 1) * (2 * reach + 1), here = 0;
		for (int waited = 0, still = 0; waited < most && still < 3; waited += 10) {
			context.waitTicks(10);
			here = context.computeOnClient(client -> {
				var at = client.player.chunkPosition();
				int found = 0;
				for (int dx = -reach; dx <= reach; dx++) {
					for (int dz = -reach; dz <= reach; dz++) {
						found += client.level.getChunkSource().hasChunk(at.x() + dx, at.z() + dz) ? 1 : 0;
					}
				}
				return client.levelRenderer.hasRenderedAllSections() ? found : -1;
			});
			still = here >= all * 0.93 ? still + 1 : 0;
		}
		if (here < all * 0.93) {
			System.out.println("[labcity] only " + here + " of " + all + " chunks are drawn, going on");
		}
	}

	private static LabCities.City city(String key) {
		return LabCities.all().stream().filter(each -> each.key.equals(key)).findFirst().orElseThrow();
	}

	/** The nth nearest square that holds such a city, once its ground was found, or null when it has none. */
	private LabCities.City find(boolean hall, int nth) {
		int[] square = server.computeOnServer(s -> {
			BlockPos capitol = Capitol.center();
			List<int[]> squares = new ArrayList<>();
			for (int x = -6; x <= 6; x++) {
				for (int z = -6; z <= 6; z++) {
					Long seed = LabCities.chosen(s.overworld().getSeed(), x, z);
					double off = Math.hypot((x + 0.5) * LabCities.GRID - capitol.getX(), (z + 0.5) * LabCities.GRID - capitol.getZ());
					if (seed != null && CityPlan.hasHall(seed) == hall && off > LabCities.NEAREST + 600) {
						squares.add(new int[] {x, z, (int) off});
					}
				}
			}
			squares.sort(java.util.Comparator.comparingInt(each -> each[2]));
			return squares.size() > nth ? squares.get(nth) : null;
		});
		if (square == null) {
			return null;
		}
		String key = square[0] + "," + square[1];
		// The next square over: near enough to be looked over and too far for anything to be made.
		int size = LabCities.GRID;
		server.runCommand("tp @a " + (square[0] * size - 40) + " 220 " + (square[1] * size + size / 2));
		long began = System.nanoTime();
		for (int waited = 0; waited < 4000; waited += 10) {
			context.waitTicks(10);
			LabCities.City city = server.computeOnServer(s -> LabCities.all().stream().filter(each -> each.key.equals(key)).findFirst().orElse(null));
			if (city != null) {
				System.out.printf(Locale.ROOT, "[labcity] square %s was looked over after %.1f s: %s%n", key, (System.nanoTime() - began) / 1e9, city.gaveUp ? "no ground" : city.x + " " + city.z + " turned " + city.turn);
				return city.gaveUp ? null : city;
			}
		}
		failures.add("square " + key + " was never looked over");
		return null;
	}

	private static double[] out(LabCities.City city, double across, double along) {
		double[] at = switch (city.turn) {
			case 1 -> new double[] {-along, across};
			case 2 -> new double[] {-across, -along};
			case 3 -> new double[] {along, -across};
			default -> new double[] {across, along};
		};
		return new double[] {city.x + 0.5 + at[0], city.z + 0.5 + at[1]};
	}

	/** Photographs a spot of the city from another. Heights are over the city's ground at each. */
	private void look(LabCities.City city, CityPlan.City plan, double across, double along, double up, double toAcross, double toAlong, double toUp, String name) {
		double[] from = out(city, across, along);
		double[] to = out(city, toAcross, toAlong);
		double low = CityLand.level(plan, city.levels, (int) toAlong) + 1 + toUp;
		server.runCommand(String.format(Locale.ROOT, "tp @a %.2f 200 %.2f", from[0], from[1]));
		context.waitTicks(10);
		double y = server.computeOnServer(s -> {
			boolean inside = CityLand.out(plan, (int) across, (int) along) == 0;
			double ground = inside ? CityLand.level(plan, city.levels, (int) along) + 1 : s.overworld().getHeight(Heightmap.Types.MOTION_BLOCKING, (int) from[0], (int) from[1]);
			return ground + up;
		});
		double dx = to[0] - from[0], dy = low - y - 1.62, dz = to[1] - from[1];
		float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
		float pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.hypot(dx, dz)));
		server.runOnServer(s -> {
			ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
			player.teleportTo(s.overworld(), from[0], y, from[1], java.util.Set.of(), yaw, pitch, true);
		});
		context.waitTicks(40);
		drawn(sight > 16 ? 2400 : 200);
		TestClient.rest(context);
		context.takeScreenshot(TestScreenshotOptions.of("labcity-" + name).withSize(1280, 720));
	}
}
