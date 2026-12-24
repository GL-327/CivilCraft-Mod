package com.civilcraft.test;

import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.LockSupport;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.network.chat.Component;

/**
 * Joins a server that is already running somewhere, for example the copy of an old world that was started with the new version, and looks
 * at what somebody who has played there before gets to see. {@code CC_JOIN} is the address. {@code CC_DO} is what to type, one command after
 * the other with semicolons between them, and a picture is taken after each. Run with {@code -Ptests=join -PtestUser=<name>}.
 */
public class JoinTest implements FabricClientGameTest {
	private static final int PATIENCE_SECONDS = 180;

	@Override
	public void runTest(ClientGameTestContext context) {
		String address = System.getenv("CC_JOIN");
		if (!TestClient.selected("join") || address == null || address.isBlank()) {
			return;
		}
		TestClient.quiet(context);
		context.runOnClient(client -> {
			ServerData server = new ServerData("trial", address, ServerData.Type.OTHER);
			server.setResourcePackStatus(ServerData.ServerPackStatus.ENABLED);
			ConnectScreen.startConnecting(new TitleScreen(), client, ServerAddress.parseString(address), server, false, null);
		});
		long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(PATIENCE_SECONDS);
		while (context.computeOnClient(client -> client.player == null || client.gui.screen() instanceof ConnectScreen)) {
			if (System.nanoTime() > end) {
				context.takeScreenshot("join-0-not-in");
				throw new AssertionError("Not in after " + PATIENCE_SECONDS + " seconds");
			}
			seconds(context, 1);
		}
		seconds(context, 25);
		context.takeScreenshot("join-1-arrival");
		where(context, "arrival");
		String[] commands = System.getenv().getOrDefault("CC_DO", "news;capital;skills").split(";");
		for (int i = 0; i < commands.length; i++) {
			String command = commands[i].strip();
			if (context.computeOnClient(client -> client.gui.screen() != null)) {
				context.getInput().pressKey(InputConstants.KEY_ESCAPE);
			}
			seconds(context, 1);
			context.runOnClient(client -> client.player.connection.sendCommand(command));
			seconds(context, command.startsWith("cca capitol") ? 40 : command.matches("(capital|spawn|tp|back|warp).*") ? 12 : 3);
			context.takeScreenshot("join-" + (i + 2) + "-" + command.replaceAll("[^a-z0-9]+", "-"));
			where(context, command);
		}
		context.runOnClient(client -> client.disconnectFromWorld(Component.literal("Done")));
		context.waitFor(client -> client.level == null, 400);
		context.setScreen(TitleScreen::new);
	}

	private static void where(ClientGameTestContext context, String after) {
		System.out.println("[join] after " + after + " at " + context.computeOnClient(client -> client.player.blockPosition().toShortString()));
	}

	/** The other server keeps its own time, so this waits for the clock and not for ticks. */
	private static void seconds(ClientGameTestContext context, int seconds) {
		long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(seconds);
		while (System.nanoTime() < end) {
			context.waitTick();
			LockSupport.parkNanos(TimeUnit.MILLISECONDS.toNanos(20));
		}
	}
}
