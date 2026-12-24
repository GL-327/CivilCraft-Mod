package com.civilcraft.world.structure;

import com.civilcraft.CivilCraft;
import com.civilcraft.test.TestClient;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.LightLayer;

/**
 * Puts one structure after the other down on flat land and photographs it from inside, where somebody on foot would see the most of it, and
 * says how much of its floor lies in the dark. {@code -Ptests=insides} runs it. {@code CC_COPIES} picks structures by id or by the copy
 * they belong to, such as {@code a1,e4}, and {@code -} stands for those of the server world.
 */
public final class InsidesTest implements FabricClientGameTest {
	private static final int VIEWS = 3, X = 600, Z = 600;
	/** How bright such a light is and how many of them a structure gets at the most. */
	private static final int LAMP = 11, MOST = 60;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("insides")) return;
		TestClient.quiet(context);
		String chosen = System.getenv("CC_COPIES");
		Set<String> wanted = chosen == null || chosen.isBlank() ? Set.of() : Set.of(chosen.toLowerCase(Locale.ROOT).split(","));
		List<String> ids = ids(wanted);
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			TestServerContext server = world.getServer();
			TestClient.sight(context, 8);
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set 5000");
			server.runCommand("gamemode spectator @a");
			server.runCommand("tp @a " + X + " 20 " + Z);
			TestClient.hud(context, false);
			TestClient.rest(context);
			for (String id : ids) {
				one(context, server, id);
			}
		}
	}

	private static void one(ClientGameTestContext context, TestServerContext server, String id) {
		StructureSpec spec = StructureSpec.load(id);
		if (spec == null) {
			System.out.println("[insides] " + id + " does not load");
			return;
		}
		List<PlacedSite> stands = new ArrayList<>();
		String refusal = server.computeOnServer(s -> {
			Placer.Check check = Placer.check(s.overworld(), spec, 0, X, Z, false);
			if (check.plan() == null) {
				return check.refusal();
			}
			stands.add(Placer.place(check.plan(), true, null));
			return null;
		});
		if (refusal != null) {
			System.out.println("[insides] " + id + " was not put down: " + refusal);
			return;
		}
		PlacedSite site = stands.getFirst();
		context.waitTicks(10);
		TestClient.rest(context);
		BlockPos low = new BlockPos(site.x, site.y + spec.ground(), site.z), high = new BlockPos(site.x + site.width - 1, site.y + spec.sizeY() - 1, site.z + site.depth - 1);
		List<double[]> views = server.computeOnServer(s -> {
			System.out.println("[insides] " + id + " " + dark(id, s.overworld(), new BlockPos(site.x, site.y, site.z), high));
			return Rooms.under(s.overworld(), low, high, VIEWS);
		});
		int n = 0;
		for (double[] at : views) {
			server.runOnServer(s -> {
				ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
				player.teleportTo(s.overworld(), at[0], at[1], at[2], Set.of(), (float) at[3], (float) at[4], true);
			});
			context.waitTicks(6);
			TestClient.rest(context);
			context.takeScreenshot(TestScreenshotOptions.of("inside-" + id + "-" + ++n).withSize(960, 540));
		}
		server.runOnServer(s -> Placer.restore(s.overworld(), site, true));
	}

	/**
	 * How much floor there is under a roof and how much of it is so dark that nobody finds their way. Says for the dark of it where a soft
	 * light that cannot be seen would help, each as {@code [insides] id lamp x y z} in the cells of the drawing.
	 */
	private static String dark(String id, ServerLevel level, BlockPos low, BlockPos high) {
		int floor = 0, dim = 0;
		Set<BlockPos> black = new LinkedHashSet<>();
		for (BlockPos at : BlockPos.betweenClosed(low.above(), high.below())) {
			if (!Rooms.stands(level, at) || !Rooms.roofed(level, at)) {
				continue;
			}
			int light = Math.max(level.getBrightness(LightLayer.BLOCK, at), level.getBrightness(LightLayer.SKY, at));
			floor++;
			dim += light < 7 ? 1 : 0;
			if (light < 3) {
				black.add(at.immutable());
			}
		}
		int all = black.size();
		for (int lamps = 0; black.size() > Math.max(8, floor / 100) && lamps < MOST; ) {
			BlockPos at = darkest(black), lamp = null;
			for (int up = 3; up > 0 && lamp == null; up--) {
				lamp = level.getBlockState(at.above(up)).isAir() ? at.above(up) : null;
			}
			black.remove(at);
			if (lamp == null) {
				continue;
			}
			lamps++;
			System.out.println("[insides] " + id + " lamp " + (lamp.getX() - low.getX()) + " " + (lamp.getY() - low.getY()) + " " + (lamp.getZ() - low.getZ()));
			Map<BlockPos, Integer> lit = new HashMap<>(Map.of(lamp, LAMP));
			Deque<BlockPos> next = new ArrayDeque<>(List.of(lamp));
			while (!next.isEmpty()) {
				BlockPos from = next.removeFirst();
				black.remove(from);
				for (Direction way : Direction.values()) {
					BlockPos to = from.relative(way);
					int left = lit.get(from) - Math.max(1, level.getBlockState(to).getLightDampening());
					if (left >= 3 && lit.getOrDefault(to, 0) < left) {
						lit.put(to, left);
						next.add(to);
					}
				}
			}
		}
		return String.format(Locale.ROOT, "has %d blocks of floor under a roof, %d%% of it dim and %d%% dark", floor, dim * 100 / Math.max(1, floor), all * 100 / Math.max(1, floor));
	}

	/** The one of forty dark spots with the most dark round it. */
	private static BlockPos darkest(Set<BlockPos> black) {
		List<BlockPos> all = List.copyOf(black);
		BlockPos best = all.getFirst();
		int most = 0, step = Math.max(1, all.size() / 40);
		for (int i = 0; i < all.size(); i += step) {
			BlockPos at = all.get(i);
			int round = (int) all.stream().filter(other -> Math.abs(other.getY() - at.getY()) < 3 && Math.abs(other.getX() - at.getX()) + Math.abs(other.getZ() - at.getZ()) < 7).count();
			if (round > most) {
				most = round;
				best = at;
			}
		}
		return best;
	}

	private static List<String> ids(Set<String> wanted) {
		Path folder = FabricLoader.getInstance().getModContainer(CivilCraft.MOD_ID).orElseThrow().findPath("data/civilcraft/structure_specs").orElseThrow();
		List<String> ids = new ArrayList<>();
		try (Stream<Path> all = Files.list(folder)) {
			for (Path file : all.filter(each -> each.toString().endsWith(".json")).sorted().toList()) {
				String id = file.getFileName().toString().replace(".json", "");
				try (Reader reader = Files.newBufferedReader(file)) {
					JsonObject drawing = JsonParser.parseReader(reader).getAsJsonObject();
					String copy = drawing.has("copy") && !drawing.get("copy").isJsonNull() ? drawing.get("copy").getAsString().toLowerCase(Locale.ROOT) : "-";
					if (wanted.isEmpty() || wanted.contains(copy) || wanted.contains(id)) {
						ids.add(id);
					}
				}
			}
		} catch (IOException error) {
			throw new UncheckedIOException(error);
		}
		return ids;
	}
}
