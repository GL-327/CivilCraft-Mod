package com.civilcraft.test;

import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.piece.Box;
import com.civilcraft.world.copies.piece.SetPiece;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;

/**
 * Photographs the great set pieces of the copies in CC_COPIES (all of them with none) from far off, from above, from each side and from
 * within, and then whatever stands at each of their named spots. Nothing is asserted: the pictures are for somebody to look at.
 * CC_VIEWS names a file of viewpoints to use in place of those, one a line: {@code C12 street -700 4 2 -400 8 2} is a copy, a name, where
 * to stand and what to look at, both counted from the middle and the ground of the copy's first piece, or of the copy when it has none.
 */
public final class PiecesTest implements FabricClientGameTest {
	private static final int CHUNKS = 22;
	private static final int NEAR = 14;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("pieces")) return;
		TestClient.quiet(context);
		String chosen = System.getenv("CC_COPIES");
		Set<String> wanted = chosen == null || chosen.isBlank() ? null : Set.of(chosen.split(","));
		context.runOnClient(client -> client.options.renderDistance().set(CHUNKS));
		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false)
			.adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			TestServerContext server = world.getServer();
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			context.waitTicks(40);
			context.runOnClient(client -> client.gui.hud.toggle());
			for (Copy copy : Copies.all()) {
				if (wanted == null || wanted.contains(copy.label)) {
					visit(context, server, copy);
				}
			}
		}
	}

	private static void visit(ClientGameTestContext context, TestServerContext server, Copy copy) {
		server.runCommand("gamemode spectator @a");
		server.runCommand("execute as @a run cca copy go \"" + copy.label + "\"");
		context.waitTicks(60);
		settle(context, "piece-" + copy.label + "-0-arrival");
		List<SetPiece> pieces = server.computeOnServer(s -> CopyWorlds.sites(copy).pieces());
		String views = System.getenv("CC_VIEWS");
		if (views != null && !views.isBlank()) {
			// A copy with no great piece is counted from its middle and from the ground there.
			BlockPos from = pieces.isEmpty() ? new BlockPos(0, server.computeOnServer(sv -> CopyWorlds.sites(copy).surface(0, 0)), 0)
				: new BlockPos(pieces.getFirst().x, pieces.getFirst().base, pieces.getFirst().z);
			for (String line : read(views)) {
				String[] view = line.trim().split("\\s+");
				if (view.length == 8 && view[0].equals(copy.label)) {
					double[] at = new double[6];
					for (int i = 0; i < 6; i++) {
						at[i] = Double.parseDouble(view[i + 2]) + (i % 3 == 0 ? from.getX() : i % 3 == 1 ? from.getY() : from.getZ()) + 0.5;
					}
					shot(context, server, copy, "piece-" + copy.label + "-" + view[1], at[0], at[1], at[2], at[3], at[4], at[5]);
				}
			}
			return;
		}
		int number = 0;
		for (SetPiece piece : pieces) {
			String name = "piece-" + copy.label + (number++ == 0 ? "" : "-" + number);
			Box box = piece.bounds();
			double x = (box.minX() + box.maxX()) / 2.0, z = (box.minZ() + box.maxZ()) / 2.0;
			double wide = Math.max(box.sizeX(), box.sizeZ()), narrow = Math.min(box.sizeX(), box.sizeZ()), tall = box.maxY() - box.minY();
			boolean alongX = box.sizeX() >= box.sizeZ();
			double back = Math.min(narrow / 2 + 120, 300);
			// Square on to the long side, a third of the way up, then from a corner high up, from the end and from the middle.
			shot(context, server, copy, name + "-1-side", alongX ? x : x - back, box.minY() + tall * 0.45 + 20, alongX ? z - back : z, x, box.minY() + tall * 0.4, z);
			shot(context, server, copy, name + "-2-above", x - Math.min(wide / 2, 200), box.maxY() + 90, z - Math.min(narrow / 2 + 60, 200), x, box.minY() + tall * 0.3, z);
			shot(context, server, copy, name + "-3-end", alongX ? box.minX() - 60 : x, box.minY() + tall * 0.4 + 12, alongX ? z : box.minZ() - 60, x, box.minY() + tall * 0.4, z);
			// CC_FAR=1 leaves the named spots out, for a look at the outlines only.
			for (var zone : System.getenv("CC_FAR") != null ? java.util.Map.<String, BlockPos>of().entrySet() : piece.zones().entrySet()) {
				BlockPos at = zone.getValue();
				shot(context, server, copy, name + "-zone-" + zone.getKey(), at.getX() + 6.5, at.getY() + 3.5, at.getZ() + 6.5, at.getX() + 0.5, at.getY() + 1, at.getZ() + 0.5);
			}
			System.out.printf(Locale.ROOT, "[pieces] %s %s is %d by %d and %.0f high%n", copy.label, copy.name, box.sizeX(), box.sizeZ(), tall);
		}
	}

	private static void shot(ClientGameTestContext context, TestServerContext server, Copy copy, String name, double x, double y, double z, double toX, double toY, double toZ) {
		server.runCommand(String.format(Locale.ROOT, "execute in civilcraft:%s run tp @a %.1f %.1f %.1f facing %.1f %.1f %.1f", copy.path(), x, y, z, toX, toY, toZ));
		settle(context, name);
	}

	private static List<String> read(String file) {
		try {
			return java.nio.file.Files.readAllLines(java.nio.file.Path.of(file));
		} catch (java.io.IOException error) {
			throw new java.io.UncheckedIOException(error);
		}
	}

	private static void settle(ClientGameTestContext context, String name) {
		// Waits until the ground for fourteen chunks round the camera is there and drawn, and no longer than two minutes.
		int still = 0, last = -1;
		for (int i = 0; i < 120 && still < 3; i++) {
			context.waitTicks(20);
			int loaded = context.computeOnClient(client -> {
				var at = client.player.chunkPosition();
				int here = 0;
				for (int dx = -NEAR; dx <= NEAR; dx++) {
					for (int dz = -NEAR; dz <= NEAR; dz++) {
						here += client.level.getChunkSource().hasChunk(at.x() + dx, at.z() + dz) ? 1 : 0;
					}
				}
				return client.levelRenderer.hasRenderedAllSections() ? here : -1;
			});
			still = loaded >= (2 * NEAR + 1) * (2 * NEAR + 1) - 8 ? still + 1 : 0;
			last = loaded;
		}
		System.out.println("[pieces] " + name + " with " + last + " chunks");
		context.takeScreenshot(name);
	}
}
