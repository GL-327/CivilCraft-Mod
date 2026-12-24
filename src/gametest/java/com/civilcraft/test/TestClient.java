package com.civilcraft.test;

import java.util.Arrays;

import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.client.InactivityFpsLimit;
import net.minecraft.client.Minecraft;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.ChunkPos;

/** Shared setup for client tests. */
public final class TestClient {
	private TestClient() {
	}

	/**
	 * Whether a test should run. {@code gradlew runClientGameTest -Ptests=vfx,gui} picks tests by name;
	 * without it only the smoke test runs, so a plain run stays quick.
	 */
	public static boolean selected(String name) {
		String wanted = System.getProperty("civilcraft.test", "smoke");
		return wanted.equals("all") || Arrays.asList(wanted.split(",")).contains(name);
	}

	/** The framework only mutes music. Tests run while someone is using the machine, so mute everything and cap the frame rate. */
	public static void quiet(ClientGameTestContext context) {
		// The hub that opens for a first join would take the next click of whatever test is running.
		com.civilcraft.core.guide.Guide.opensByItself(false);
		context.runOnClient(client -> {
			client.options.getSoundSourceOptionInstance(SoundSource.MASTER).set(0.0);
			client.options.framerateLimit().set(30);
			// Nobody touches a key in a test, and after ten minutes of that the game draws ten frames a second and the server waits for each.
			client.options.inactivityFpsLimit().set(InactivityFpsLimit.MINIMIZED);
		});
	}

	/** Lets the client see this many chunks far. Said to the server as well, which sends no more land than it was asked for when somebody joined. */
	public static void sight(ClientGameTestContext context, int chunks) {
		context.runOnClient(client -> {
			client.options.renderDistance().set(chunks);
			client.options.broadcastOptions();
		});
	}

	/** Shows the interface or takes it out of the picture. */
	public static void hud(ClientGameTestContext context, boolean shown) {
		context.runOnClient(client -> {
			if (client.gui.hud.isHidden() == shown) {
				client.gui.hud.toggle();
			}
		});
	}

	/** Waits until the land near the camera is there and drawn, half a minute at most. The game's own wait gives up after ten seconds on a busy computer. */
	public static void rest(ClientGameTestContext context) {
		for (int tries = 0, still = 0; tries < 60 && still < 3; tries++) {
			context.waitTicks(10);
			still = context.computeOnClient(client -> here(client) && client.levelRenderer.hasRenderedAllSections()) ? still + 1 : 0;
		}
	}

	/** Whether the land for six chunks round the camera has come over, or for as many as this client sees. */
	private static boolean here(Minecraft client) {
		int reach = Math.min(client.options.getEffectiveRenderDistance() - 2, 6);
		ChunkPos at = client.player.chunkPosition();
		for (int dx = -reach; dx <= reach; dx++) {
			for (int dz = -reach; dz <= reach; dz++) {
				if (!client.level.getChunkSource().hasChunk(at.x() + dx, at.z() + dz)) {
					return false;
				}
			}
		}
		return true;
	}
}
