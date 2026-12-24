package com.civilcraft.world.labs;

import com.civilcraft.test.TestClient;
import com.civilcraft.world.structure.PlacedSite;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.Rooms;
import com.civilcraft.world.structure.StructureSpec;
import com.civilcraft.world.structure.Structures;
import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;

/**
 * Raises one lab city on flat land and photographs every room of its buildings from where somebody on foot would see the most of it.
 * {@code -Ptests=labrooms} runs it. {@code CC_COPIES} picks some of the buildings, such as {@code office,store,ringhall}.
 */
public final class LabRoomsTest implements FabricClientGameTest {
	private static final int LARGE = 500;
	/** How many views of a building that names no rooms. */
	private static final int FLOORS = 9;

	/** One picture: where it is taken from and what it shows. */
	private record Shot(String name, double[] at) {
	}

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("labrooms")) return;
		TestClient.quiet(context);
		String chosen = System.getenv("CC_COPIES");
		Set<String> wanted = new LinkedHashSet<>(chosen == null || chosen.isBlank() ? List.of() : List.of(chosen.split(",")));
		long seed = seed(wanted);
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			TestServerContext server = world.getServer();
			TestClient.rest(context);
			TestClient.sight(context, 12);
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set 3500");
			server.runCommand("gamemode spectator @a");
			TestClient.hud(context, false);
			LabCities.City city = server.computeOnServer(s -> LabCities.raise(s.overworld(), seed, 3000, 3000));
			for (int waited = 0; waited < 6000 && !server.computeOnServer(s -> city.built); waited += 10) {
				context.waitTicks(10);
			}
			if (!server.computeOnServer(s -> city.built)) {
				throw new AssertionError("labrooms: the city never stood, it got to stage " + city.stage + " and piece " + city.next);
			}
			List<PlacedSite> buildings = server.computeOnServer(s -> {
				Set<String> seen = new LinkedHashSet<>();
				return Structures.sites().stream().filter(site -> site.spec.startsWith("lab_city_") && !CityPlan.inStreet(site.spec) && Math.hypot(site.x - city.x, site.z - city.z) < 400)
					.filter(site -> wanted.isEmpty() || wanted.contains(site.spec.substring(9))).filter(site -> seen.add(site.spec)).toList();
			});
			for (PlacedSite site : buildings) {
				server.runCommand("tp @a " + (site.x + site.width / 2) + " " + (site.y + 40) + " " + (site.z + site.depth / 2));
				context.waitTicks(20);
				TestClient.rest(context);
				List<Shot> shots = server.computeOnServer(s -> shots(s.overworld(), site));
				System.out.println("[labrooms] " + site.spec + " " + shots.stream().map(Shot::name).toList());
				for (Shot shot : shots) {
					server.runOnServer(s -> {
						ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
						player.teleportTo(s.overworld(), shot.at()[0], shot.at()[1], shot.at()[2], Set.of(), (float) shot.at()[3], (float) shot.at()[4], true);
					});
					context.waitTicks(12);
					TestClient.rest(context);
					context.takeScreenshot(TestScreenshotOptions.of("room-" + site.spec.substring(9) + "-" + shot.name()).withSize(1280, 720));
				}
			}
		}
	}

	/** The rooms the drawing names, or the whole building where it names none. */
	private static List<Shot> shots(net.minecraft.server.level.ServerLevel level, PlacedSite site) {
		StructureSpec spec = StructureSpec.load(site.spec);
		Collection<StructureSpec.Zone> rooms = spec.zones().isEmpty()
			? List.of(new StructureSpec.Zone("whole", 0, spec.ground() + 1, 0, spec.sizeX() - 1, spec.sizeY() - 1, spec.sizeZ() - 1)) : spec.zones();
		List<Shot> shots = new ArrayList<>();
		for (StructureSpec.Zone room : rooms) {
			int[] a = Placer.turn(spec, site.rotation, room.minX(), room.minZ()), b = Placer.turn(spec, site.rotation, room.maxX(), room.maxZ());
			BlockPos low = new BlockPos(site.x + Math.min(a[0], b[0]), site.y + room.minY(), site.z + Math.min(a[1], b[1]));
			BlockPos high = new BlockPos(site.x + Math.max(a[0], b[0]), site.y + room.maxY(), site.z + Math.max(a[1], b[1]));
			int size = (room.maxX() - room.minX() + 1) * (room.maxZ() - room.minZ() + 1);
			List<double[]> views = "whole".equals(room.name()) ? Rooms.under(level, low, high, FLOORS) : Rooms.in(level, low, high, size > LARGE ? 2 : 1);
			for (int i = 0; i < views.size(); i++) {
				shots.add(new Shot(room.name() + (i == 0 ? "" : "-" + (i + 1)), views.get(i)));
			}
			if (views.isEmpty()) {
				System.out.println("[labrooms] nobody fits into " + site.spec + " " + room.name());
			}
		}
		return shots;
	}

	/** A city that has all the buildings asked for, or as many different ones as a city can have. */
	private static long seed(Set<String> wanted) {
		long best = 4;
		int most = -1;
		for (long seed = 4; seed < 3000; seed++) {
			Set<String> has = new LinkedHashSet<>();
			CityPlan.layout(seed).pieces().forEach(piece -> has.add(piece.spec().substring(9)));
			int count = wanted.isEmpty() ? has.size() + (CityPlan.hasHall(seed) ? 1 : 0) : (int) wanted.stream().filter(has::contains).count();
			if (count > most) {
				most = count;
				best = seed;
			}
		}
		return best;
	}
}
