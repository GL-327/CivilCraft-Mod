package com.civilcraft.world.labs;

import com.civilcraft.test.TestClient;
import java.util.List;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;

/**
 * Goes to the place of every wrecked lab of a new world and photographs what went up there. Everybody gets into the copies through
 * one of them, so the test fails when one of them found no ground. Run with {@code -Ptests=labs}.
 */
public final class LabsTest implements FabricClientGameTest {
	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("labs")) return;
		TestClient.quiet(context);
		context.runOnClient(client -> client.options.renderDistance().set(12));
		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false).adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			TestServerContext server = world.getServer();
			for (String line : new String[] {"gamerule advance_time false", "gamerule spawn_mobs false", "gamerule send_command_feedback false", "time set noon", "gamemode creative @a"}) {
				server.runCommand(line);
			}
			context.runOnClient(client -> client.gui.hud.toggle());
			List<String> keys = server.computeOnServer(s -> Labs.all().stream().map(lab -> lab.key).toList());
			int lost = 0;
			for (String key : keys) {
				boolean stands = LabDials.reach(context, server, key);
				lost += stands ? 0 : 1;
				String where = server.computeOnServer(s -> LabDials.lab(key).spec + " in ring " + LabDials.lab(key).ring + " at " + LabDials.lab(key).x + " " + LabDials.lab(key).z + ", moved " + LabDials.lab(key).moved + " times");
				System.out.println("[labs] " + key + " " + where + (stands ? " stands" : " FOUND NO GROUND"));
				if (stands) {
					server.runOnServer(s -> LabDials.look(s.getPlayerList().getPlayers().getFirst(), LabDials.door(key), 34, 16));
					context.waitTicks(60);
					TestClient.rest(context);
				}
				context.takeScreenshot(TestScreenshotOptions.of("lab-" + key).withSize(1280, 720));
			}
			context.runOnClient(client -> client.gui.hud.toggle());
			System.out.println("[labs] " + (keys.size() - lost) + " of " + keys.size() + " stand");
			if (lost > 0) {
				throw new AssertionError(lost + " of " + keys.size() + " labs found no ground");
			}
		}
	}
}
