package com.civilcraft.test;

import com.civilcraft.core.Tasks;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.capitol.rail.Monorail;
import com.civilcraft.world.station.Stations;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Locale;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;

/**
 * Builds the Capitol and walks round it with a camera. {@code -Ptests=city} takes the pictures of the list below, or those of the file
 * CC_VIEWS names, one a line: a name, where to stand and what to look at in the city's frame (x east, z south, the crossing of the hall
 * at 0 0, people stand at y 1), then any of {@code night} and {@code train=ticks}, which stops the trains at that tick of their timetable.
 * {@code city-play} lands on the dome, dies and rides a train to see where somebody ends up.
 */
public final class CityTest implements FabricClientGameTest {
	private static final int CHUNKS = 20;
	private static final String[] VIEWS = {
		"sky-south 0 120 235 0 0 0", "sky-east 220 120 60 0 5 0", "sky-west -220 130 -60 0 5 0", "sky-north 30 120 -230 0 0 0", "sky-night 150 110 190 0 5 10 night",
		"gate 0 7 160 0 14 60", "avenue 6 3 100 0 16 0", "hall-front 0 5 62 0 22 0", "hall-inside 0 2 20 0 14 -10", "hall-table 7 4 9 0 2 0", "hall-dome 0 13 16 0 40 0",
		"hall-train 20 14.5 4 0 13 0 train=20", "hall-shops 0 3 36 0 3 0", "hall-gallery -19 9 0 10 6 6", "hall-night 0 3 20 0 16 -10 night",
		"square-east 70 9 24 70 8 -40", "works 72 14 -14 40 9 -34", "square-west -70 9 24 -72 9 -40", "bank -66 6 34 -92 10 22",
		"north -30 12 -50 0 10 -110", "lake -58 12 132 -72 4 92", "quay-night -58 12 132 -72 4 92 night", "doorway-hall 62 3 72 62 6 92",
		"avenue-night 6 3 100 0 16 0 night", "yard 62 12 -66 62 3 -92", "library-in -59 4 -70 -59 8 -96", "assembly-in 0 9 -78 0 14 -104",
		"observatory 10 40 -40 -96 24 -73"};

	@Override
	public void runTest(ClientGameTestContext context) {
		boolean photos = TestClient.selected("city");
		boolean play = TestClient.selected("city-play");
		if (!photos && !play) return;
		TestClient.quiet(context);
		context.runOnClient(client -> client.options.renderDistance().set(CHUNKS));
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			TestServerContext server = world.getServer();
			context.waitTicks(60);
			for (String each : new String[] {"gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false", "gamerule immediate_respawn true",
				"gamerule send_command_feedback false", "time set noon", "gamemode spectator @a", "tp @a 0 -60 0 0 0", "execute as @a at @s run cca capitol set",
				"execute as @a at @s run cca capitol build"}) {
				server.runCommand(each);
			}
			int ticks = 0;
			long worst = 0;
			while (!server.computeOnServer(s -> Capitol.isDesigned()) && ticks < 6000) {
				context.waitTicks(10);
				ticks += 10;
				worst = Math.max(worst, server.computeOnServer(s -> s.getAverageTickTimeNanos() / 1_000_000));
			}
			if (ticks >= 6000) {
				throw new AssertionError("The city was not finished in five minutes");
			}
			System.out.println("[city] built in " + ticks + " ticks, the slowest average tick was " + worst + " ms, " + server.computeOnServer(s -> Stations.all().size()) + " stations");
			context.waitTicks(100);
			if (photos) {
				context.runOnClient(client -> client.gui.hud.toggle());
				String views = System.getenv("CC_VIEWS");
				for (String line : views == null || views.isBlank() ? List.of(VIEWS) : read(views)) {
					if (!line.isBlank()) {
						view(context, server, line.trim().split("\\s+"));
					}
				}
				context.runOnClient(client -> client.gui.hud.toggle());
			}
			if (play) {
				play(context, server);
			}
		}
	}

	private static void view(ClientGameTestContext context, TestServerContext server, String[] view) {
		boolean night = false;
		Long train = null;
		for (int i = 7; i < view.length; i++) {
			night |= view[i].equals("night");
			train = view[i].startsWith("train=") ? Long.valueOf(view[i].substring(6)) : train;
		}
		server.runCommand("time set " + (night ? "midnight" : "noon"));
		Long at = train;
		server.runOnServer(s -> Monorail.hold(at));
		BlockPos spawn = server.computeOnServer(s -> Capitol.center());
		double[] n = new double[6];
		for (int i = 0; i < 6; i++) {
			n[i] = Double.parseDouble(view[i + 1]) + (i % 3 == 0 ? spawn.getX() + 0.5 : i % 3 == 1 ? spawn.getY() - 1 : spawn.getZ() - 11.5);
		}
		// The camera is where the eyes are.
		server.runCommand(String.format(Locale.ROOT, "tp @a %.2f %.2f %.2f facing %.2f %.2f %.2f", n[0], n[1] - 1.62, n[2], n[3], n[4], n[5]));
		int still = 0;
		int chunks = 0;
		for (int i = 0; i < 60 && still < 4; i++) {
			context.waitTicks(10);
			int now = context.computeOnClient(client -> client.level.getChunkSource().getLoadedChunksCount());
			still = now == chunks && context.computeOnClient(client -> client.levelRenderer.hasRenderedAllSections()) ? still + 1 : 0;
			chunks = now;
		}
		context.takeScreenshot(TestScreenshotOptions.of("city-" + view[0]).withSize(1600, 900));
	}

	private static List<String> read(String file) {
		try {
			return Files.readAllLines(Path.of(file));
		} catch (IOException error) {
			throw new UncheckedIOException(error);
		}
	}

	private static ServerPlayer player(net.minecraft.server.MinecraftServer server) {
		return server.getPlayerList().getPlayers().getFirst();
	}

	private static void play(ClientGameTestContext context, TestServerContext server) {
		server.runOnServer(s -> Monorail.hold(null));
		server.runCommand("gamemode survival @a");
		// Everybody without a bed wakes at the spawn, which the game takes for the top of the dome.
		server.runCommand("kill @a");
		context.waitTicks(80);
		double high = server.computeOnServer(s -> player(s).getY() - Capitol.center().getY());
		System.out.println("[city] woke " + high + " blocks over the floor of the hall");
		if (Math.abs(high) > 2) {
			throw new AssertionError("Somebody without a bed wakes " + high + " blocks over the floor of the hall");
		}
		server.runCommand("effect give @a resistance infinite 4 true");
		menus(context, server);
		thereAndBack(context, server);
		// A train stands in the hall at some point of every round.
		boolean on = false;
		for (int waited = 0; waited < 2400 && !on; waited += 5) {
			on = server.computeOnServer(s -> Monorail.boardAny(player(s)));
			context.waitTicks(5);
		}
		if (!on) {
			throw new AssertionError("Nobody could get on a train in two minutes");
		}
		context.waitTicks(30);
		context.takeScreenshot(TestScreenshotOptions.of("city-ride-1").withSize(1600, 900));
		long began = server.computeOnServer(s -> Tasks.tick());
		for (int i = 2; i < 6; i++) {
			context.waitTicks(90);
			context.takeScreenshot(TestScreenshotOptions.of("city-ride-" + i).withSize(1600, 900));
		}
		boolean riding = server.computeOnServer(s -> player(s).isPassenger());
		BlockPos where = server.computeOnServer(s -> player(s).blockPosition().subtract(Capitol.center()));
		System.out.println("[city] after " + (server.computeOnServer(s -> Tasks.tick()) - began) + " ticks on the train: riding " + riding + " at " + where.toShortString());
		if (!riding) {
			throw new AssertionError("The rider fell off the train");
		}
		context.getInput().holdKeyFor(options -> options.keyShift, 6);
		context.waitTicks(40);
		BlockPos off = server.computeOnServer(s -> player(s).blockPosition().subtract(Capitol.center()));
		boolean stands = server.computeOnServer(s -> player(s).onGround() && !player(s).isPassenger());
		System.out.println("[city] got off at " + off.toShortString() + ", stands " + stands);
		context.takeScreenshot(TestScreenshotOptions.of("city-ride-off").withSize(1600, 900));
	}

	/** The menus somebody opens in the city, one picture of each. */
	private static void menus(ClientGameTestContext context, TestServerContext server) {
		for (String command : new String[] {"citypass", "where", "warp"}) {
			server.runCommand("execute as @a run " + command);
			context.waitTicks(15);
			context.takeScreenshot(TestScreenshotOptions.of("city-menu-" + command).withSize(1280, 720));
			if (!context.computeOnClient(client -> client.player.containerMenu != client.player.inventoryMenu)) {
				throw new AssertionError("/" + command + " opened no menu");
			}
			context.runOnClient(client -> client.player.closeContainer());
			context.waitTicks(5);
		}
	}

	/** To the city with /capital from far away and back with /back. */
	private static void thereAndBack(ClientGameTestContext context, TestServerContext server) {
		server.runCommand("execute as @a at @s run spreadplayers ~900 ~ 0 5 false @s");
		context.waitTicks(70);
		BlockPos before = server.computeOnServer(s -> player(s).blockPosition());
		server.runCommand("execute as @a run capital");
		context.waitTicks(70);
		double there = Math.sqrt(server.computeOnServer(s -> player(s).blockPosition().distSqr(Capitol.center())));
		server.runCommand("execute as @a run back");
		context.waitTicks(70);
		double back = Math.sqrt(server.computeOnServer(s -> player(s).blockPosition().distSqr(before)));
		System.out.println("[city] /capital led " + there + " blocks from its middle and /back " + back + " blocks from the start");
		if (there > 6 || back > 3) {
			throw new AssertionError("/capital or /back led to the wrong place");
		}
		server.runCommand("execute as @a run capital");
		context.waitTicks(70);
	}
}
