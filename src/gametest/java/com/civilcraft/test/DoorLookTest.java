package com.civilcraft.test;

import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.DoorDials;
import com.civilcraft.world.copies.Gates;
import java.util.Locale;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;

/**
 * Photographs the doorway people come into each copy of CC_COPIES by, from in front, from both sides, from close up and from behind, then
 * walks through it and says where that ends. Run with {@code -Ptests=doorlook}.
 */
public final class DoorLookTest implements FabricClientGameTest {
	/** What each picture is called and where it is taken from: across, up and out from the middle of the sill, then what it looks at. */
	private static final Object[][] SPOTS = {
		{"front", 0.0, 1.7, -9.0, 0.0, 3.6}, {"left", 6.0, 1.7, -7.0, 0.0, 3.0}, {"right", -6.0, 1.7, -7.0, 0.0, 3.0}, {"close", 0.4, 1.62, -3.0, 0.0, 2.6},
		{"nearer", -1.8, 1.62, -2.2, 0.0, 2.2}, {"works", 13.0, 9.0, -15.0, 0.0, 4.0}, {"behind", 3.0, 1.7, 8.0, 0.0, 3.4}};

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("doorlook")) return;
		TestClient.quiet(context);
		String chosen = System.getenv("CC_COPIES");
		context.runOnClient(client -> client.options.renderDistance().set(10));
		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false)
			.adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			TestServerContext server = world.getServer();
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			context.waitTicks(40);
			context.runOnClient(client -> client.gui.hud.toggle());
			for (String asked : (chosen == null || chosen.isBlank() ? "A1" : chosen).split(",")) {
				// A1 is the doorway of A1 as it stands, A1-D11 the same one turned to D11.
				String label = asked.split("-")[0];
				Copy copy = Copies.byLabel(label), to = asked.contains("-") ? Copies.byLabel(asked.split("-")[1]) : null;
				server.runCommand("gamemode creative @a");
				server.runCommand("execute as @a run cca copy go \"" + label + "\"");
				context.waitTicks(80);
				server.runCommand("execute as @a at @s run fly @s");
				BlockPos sill = server.computeOnServer(s -> Gates.threshold(CopyWorlds.sites(copy).arrival()));
				server.runCommand("gamemode spectator @a");
				if (to != null) {
					context.waitTicks(60);
					server.runOnServer(s -> DoorDials.turn(copy, to));
				}
				for (Object[] spot : SPOTS) {
					server.runCommand(String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %.2f %.2f %.2f facing %.2f %.2f %.2f", copy.path(),
						sill.getX() + 0.5 + (double) spot[1], sill.getY() + (double) spot[2] - 1.62, sill.getZ() + 0.5 + (double) spot[3],
						sill.getX() + 0.5 + (double) spot[4], sill.getY() + (double) spot[5], sill.getZ() + 0.5));
					context.waitTicks("front".equals(spot[0]) ? 120 : 24);
					context.takeScreenshot(TestScreenshotOptions.of("doorlook-" + asked + "-" + spot[0]).withSize(1280, 720));
				}
				// On foot now, straight at the light. A doorway turned to a copy that is not open to them yet holds against anybody but a creative player.
				server.runCommand(to == null ? "gamemode survival @a" : "gamemode creative @a");
				server.runCommand(String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %.2f %d %.2f 0 0", copy.path(), sill.getX() + 0.5, sill.getY(), sill.getZ() - 1.5));
				context.waitTicks(10);
				context.getInput().holdKeyFor(options -> options.keyUp, 24);
				String aim = to == null ? "minecraft:overworld" : "civilcraft:" + to.path();
				for (int waited = 0; waited < 1200 && !aim.equals(world(server)); waited += 10) {
					context.waitTicks(10);
				}
				context.waitTicks(30);
				String where = world(server);
				System.out.println("[doorlook] walked through the doorway of " + asked + " and ended in " + where);
				context.takeScreenshot(TestScreenshotOptions.of("doorlook-" + asked + "-through").withSize(1280, 720));
				if (!where.equals(aim)) {
					throw new AssertionError("The doorway of " + asked + " led to " + where + " and not to " + aim);
				}
			}
			context.runOnClient(client -> client.gui.hud.toggle());
		}
	}

	private static String world(TestServerContext server) {
		return server.computeOnServer(s -> s.getPlayerList().getPlayers().getFirst().level().dimension().identifier().toString());
	}
}
