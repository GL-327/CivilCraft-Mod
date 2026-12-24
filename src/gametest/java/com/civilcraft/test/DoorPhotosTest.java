package com.civilcraft.test;

import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Gates;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.Set;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

/**
 * Takes what a doorway shows of each copy in CC_COPIES (all of them with none): five square pictures from where people step out of it,
 * and how far off everything ahead is. {@code tools/doorway.py} makes the sprites from them. Run with {@code -Ptests=doorphotos}.
 */
public final class DoorPhotosTest implements FabricClientGameTest {
	/** Texels across the half sphere of distances. The picture is twice as fine. */
	private static final int REACH = 128;
	private static final double FURTHEST = 192;
	private static final int NEAR = 11;
	/** Pixels on a side of each picture. */
	private static final int SIDE = 720;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("doorphotos")) return;
		TestClient.quiet(context);
		String chosen = System.getenv("CC_COPIES");
		Set<String> wanted = chosen == null || chosen.isBlank() ? null : Set.of(chosen.split(","));
		Gates.dark(true);
		context.runOnClient(client -> {
			client.options.renderDistance().set(16);
			client.options.fov().set(90);
			client.options.fovEffectScale().set(0.0);
			client.options.bobView().set(false);
		});
		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false)
			.adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			TestServerContext server = world.getServer();
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set 3000");
			context.waitTicks(40);
			context.runOnClient(client -> client.gui.hud.toggle());
			if (wanted == null || wanted.contains("home")) {
				photograph(context, server, "home", "minecraft:overworld");
			}
			for (Copy copy : Copies.all()) {
				if (wanted == null || wanted.contains(copy.label)) {
					server.runCommand("gamemode spectator @a");
					server.runCommand("execute as @a run cca copy go \"" + copy.label + "\"");
					context.waitTicks(60);
					// This one is black where nobody has hung a lamp, and a black doorway shows nothing at all.
					server.runCommand(copy.label.equals("F10") ? "effect give @a minecraft:night_vision infinite 0 true" : "effect clear @a minecraft:night_vision");
					photograph(context, server, copy.path(), "civilcraft:" + copy.path());
				}
			}
			context.runOnClient(client -> client.gui.hud.toggle());
		} finally {
			Gates.dark(false);
		}
	}

	private static void photograph(ClientGameTestContext context, TestServerContext server, String name, String world) {
		server.runCommand("gamemode spectator @a");
		// A copy opens when its land has been worked out, which takes a while on a busy machine.
		for (int waited = 0; waited < 2400 && server.computeOnServer(s -> level(s, world) == null); waited += 10) {
			context.waitTicks(10);
		}
		BlockPos feet = server.computeOnServer(s -> {
			ServerLevel level = level(s, world);
			Copy copy = Copies.of(level);
			// The server world is seen from where the first town would be founded, looking out over open land.
			return copy == null ? lookout(level) : clear(level, Gates.threshold(CopyWorlds.sites(copy).arrival()));
		});
		Vec3 eye = new Vec3(feet.getX() + 0.5, feet.getY() + 1.62, feet.getZ() + 0.5);
		String[] faces = {"f", "r", "l", "u", "d"};
		float[][] turns = {{180, 0}, {270, 0}, {90, 0}, {180, -90}, {180, 90}};
		for (int i = 0; i < faces.length; i++) {
			server.runCommand(String.format(Locale.ROOT, "execute in %s run tp @a %.3f %.3f %.3f %.1f %.1f", world, eye.x, eye.y - 1.62, eye.z, turns[i][0], turns[i][1]));
			settle(context, i == 0 ? 90 : 12);
			// The window itself keeps its size, since the hidden desktop loses the graphics device when it changes.
			context.takeScreenshot(TestScreenshotOptions.of("door-" + name + "-" + faces[i]).withSize(SIDE, SIDE));
		}
		byte[] near = server.computeOnServer(s -> distances(level(s, world), eye));
		try {
			Path folder = Path.of("screenshots");
			Files.createDirectories(folder);
			Files.write(folder.resolve("door-" + name + ".near"), near);
		} catch (IOException error) {
			throw new UncheckedIOException(error);
		}
		System.out.println("[doorphotos] " + name + " from " + feet.toShortString());
	}

	/** The first spot from here up with nothing in front of the eyes: the machine that clears the ground round a doorway is not built for the pictures. */
	private static BlockPos clear(ServerLevel level, BlockPos sill) {
		BlockPos at = sill;
		while (at.getY() < sill.getY() + 24 && !(level.getBlockState(at).isAir() && level.getBlockState(at.above()).isAir() && level.getBlockState(at.above().north()).isAir())) {
			at = at.above();
		}
		return at;
	}

	/** The spot near spawn with the most to see to the north: ground and trees at every distance and not a hillside in the face. */
	private static BlockPos lookout(ServerLevel level) {
		BlockPos spawn = level.getRespawnData().pos(), best = spawn;
		double most = -1;
		for (int dx = -128; dx <= 128; dx += 16) {
			for (int dz = -96; dz <= 96; dz += 16) {
				BlockPos at = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, spawn.offset(dx, 0, dz));
				if (!level.getFluidState(at.below()).isEmpty()) {
					continue;
				}
				double sees = 0;
				for (int i = -6; i <= 6; i++) {
					for (int j = -2; j <= 3; j++) {
						Vec3 eye = Vec3.atBottomCenterOf(at).add(0, 1.62, 0), to = eye.add(new Vec3(i / 7.0, j / 9.0, -1).normalize().scale(FURTHEST));
						BlockHitResult hit = level.clip(new ClipContext(eye, to, ClipContext.Block.OUTLINE, ClipContext.Fluid.ANY, CollisionContext.empty()));
						double far = hit.getLocation().distanceTo(eye);
						sees += hit.getType() == HitResult.Type.MISS ? 0.2 : far < 6 ? -1 : Math.min(1, far / 40);
					}
				}
				if (sees > most) {
					most = sees;
					best = at;
				}
			}
		}
		return best;
	}

	private static ServerLevel level(MinecraftServer server, String world) {
		return server.getLevel(ResourceKey.create(Registries.DIMENSION, Identifier.parse(world)));
	}

	/** How near everything ahead is, laid out as the picture is: right and down over the half sphere that looks north, 255 / (1 + blocks / 6) and 0 for nothing. */
	private static byte[] distances(ServerLevel level, Vec3 eye) {
		byte[] near = new byte[REACH * REACH];
		for (int j = 0; j < REACH; j++) {
			for (int i = 0; i < REACH; i++) {
				double x = ((i + 0.5) / REACH - 0.5) / 0.49, y = -((j + 0.5) / REACH - 0.5) / 0.49;
				double flat = Math.hypot(x, y);
				if (flat > 0.999) {
					x *= 0.999 / flat;
					y *= 0.999 / flat;
				}
				double ahead = Math.sqrt(Math.max(0, 1 - x * x - y * y));
				Vec3 to = eye.add(x * FURTHEST, y * FURTHEST, -ahead * FURTHEST);
				BlockHitResult hit = level.clip(new ClipContext(eye, to, ClipContext.Block.OUTLINE, ClipContext.Fluid.ANY, CollisionContext.empty()));
				near[j * REACH + i] = hit.getType() == HitResult.Type.MISS ? 0 : (byte) Math.max(1, Math.round(255 / (1 + hit.getLocation().distanceTo(eye) / 6)));
			}
		}
		return near;
	}

	private static void settle(ClientGameTestContext context, int seconds) {
		int still = 0;
		for (int i = 0; i < seconds * 2 && still < 3; i++) {
			context.waitTicks(10);
			boolean there = context.computeOnClient(client -> {
				var at = client.player.chunkPosition();
				int here = 0;
				for (int dx = -NEAR; dx <= NEAR; dx++) {
					for (int dz = -NEAR; dz <= NEAR; dz++) {
						here += client.level.getChunkSource().hasChunk(at.x() + dx, at.z() + dz) ? 1 : 0;
					}
				}
				return client.levelRenderer.hasRenderedAllSections() && here >= (2 * NEAR + 1) * (2 * NEAR + 1) - 6;
			});
			still = there ? still + 1 : 0;
		}
	}
}
