package com.civilcraft.test;

import com.civilcraft.items.CustomItems;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.CameraType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Block;

/**
 * Shows the fresh look beside the game as it comes: the same country, the same wall of blocks and the same things in the hand, once
 * with the pack and once without. Then the inventory pictures of the custom items. {@code -Ptests=fresh}.
 */
public final class FreshLookTest implements FabricClientGameTest {
	private static final String PACK = "civilcraft-look.zip";
	private static final String[] HELD = {"netherite_sword", "diamond_pickaxe", "bow", "crossbow", "fishing_rod", "lava_bucket", "bread",
		"enchanted_book", "lantern", "oak_boat", "saddle", "egg", "snowball", "cooked_beef", "pumpkin_pie", "cake", "armor_stand", "item_frame",
		"minecart", "chest_minecart", "water_bucket", "axolotl_bucket", "name_tag", "lead", "firework_rocket", "ender_eye", "blaze_rod", "trial_key",
		"wheat", "stick", "white_dye", "red_candle", "bell", "brewing_stand", "cauldron", "hopper", "campfire", "flower_pot", "skull_pottery_sherd",
		"silence_armor_trim_smithing_template", "book", "writable_book", "emerald", "nether_star", "heart_of_the_sea", "rabbit_foot", "sea_pickle",
		"melon_slice", "cookie", "glow_berries", "golden_horse_armor", "powder_snow_bucket", "sniffer_egg", "wheat_seeds"};
	private static final int WIDE = 16;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("fresh")) return;
		TestClient.quiet(context);
		put();
		context.runOnClient(client -> client.options.renderDistance().set(12));
		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false)
			.adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			TestServerContext server = world.getServer();
			settle(context);
			for (String each : new String[] {"gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false", "gamerule send_command_feedback false",
				"time set 3000", "gamemode creative @a"}) {
				server.runCommand(each);
			}
			BlockPos wall = wall(server);
			context.runOnClient(client -> client.gui.hud.toggle());
			for (boolean on : new boolean[] {true, false}) {
				wear(context, on);
				String end = on ? "-on" : "-off";
				land(context, world, server, end);
				blocks(context, world, server, wall, end);
				if (on) {
					hands(context, server, end);
				}
			}
			wear(context, true);
			icons(context, server);
		}
	}

	private static void put() {
		try {
			Path packs = FabricLoader.getInstance().getGameDir().resolve("resourcepacks");
			Files.createDirectories(packs);
			try (var in = FreshLookTest.class.getClassLoader().getResourceAsStream(PACK)) {
				if (in == null) {
					throw new AssertionError(PACK + " is not among the resources");
				}
				Files.copy(in, packs.resolve(PACK), StandardCopyOption.REPLACE_EXISTING);
			}
		} catch (IOException error) {
			throw new UncheckedIOException(error);
		}
	}

	private static void wear(ClientGameTestContext context, boolean on) {
		CompletableFuture<Void> done = context.computeOnClient(client -> {
			var packs = client.getResourcePackRepository();
			packs.reload();
			List<String> chosen = new ArrayList<>(packs.getSelectedIds());
			chosen.removeIf(id -> id.contains(PACK));
			if (on) {
				chosen.add("file/" + PACK);
			}
			packs.setSelected(chosen);
			return client.reloadResourcePacks();
		});
		context.waitFor(client -> done.isDone(), 2400);
		context.waitTicks(40);
	}

	private static void land(ClientGameTestContext context, TestSingleplayerContext world, TestServerContext server, String end) {
		server.runCommand("gamemode spectator @a");
		double[][] at = {{0, 40, 5, 200, 12}, {60, 40, 9, 210, 14}, {-80, 60, 4, 120, 8}};
		for (int i = 0; i < at.length; i++) {
			double[] v = at[i];
			server.runOnServer(s -> {
				ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
				BlockPos spawn = s.overworld().getRespawnData().pos();
				int x = spawn.getX() + (int) v[0], z = spawn.getZ() + (int) v[1];
				s.overworld().getChunk(x >> 4, z >> 4);
				int y = s.overworld().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z);
				player.teleportTo(s.overworld(), x + 0.5, y + v[2], z + 0.5, java.util.Set.of(), (float) v[3], (float) v[4], true);
			});
			context.waitTicks(60);
			settle(context);
			shot(context, "fresh-land-" + (i + 1) + end);
		}
	}

	/** Every block whose texture the pack changes, in a wall high over the ground. */
	private static BlockPos wall(TestServerContext server) {
		List<String> names = new ArrayList<>();
		for (String name : textures()) {
			String block = name.replaceAll("(_top|_side|_side_overlay|_snow)$", "");
			if (!names.contains(block)) {
				names.add(block);
			}
		}
		return server.computeOnServer(s -> {
			BlockPos corner = s.overworld().getRespawnData().pos().atY(200);
			int n = 0;
			for (String name : names) {
				Block block = BuiltInRegistries.BLOCK.getOptional(Identifier.withDefaultNamespace(name)).orElse(null);
				if (block == null) {
					System.out.println("[fresh] no block is called " + name);
					continue;
				}
				// Two by two, so that the seams of a texture can be seen.
				BlockPos at = corner.offset(n % WIDE * 2, -(n / WIDE) * 2, 0);
				for (int i = 0; i < 4; i++) {
					s.overworld().setBlock(at.offset(i % 2, -(i / 2), 0), block.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
				}
				n++;
			}
			return corner;
		});
	}

	private static List<String> textures() {
		Path folder = Path.of(System.getProperty("civilcraft.project", "../../..")).resolve("look/assets/minecraft/textures/block");
		try (Stream<Path> files = Files.list(folder)) {
			return files.map(file -> file.getFileName().toString()).filter(name -> name.endsWith(".png")).map(name -> name.substring(0, name.length() - 4)).sorted().toList();
		} catch (IOException error) {
			throw new UncheckedIOException(error);
		}
	}

	private static void blocks(ClientGameTestContext context, TestSingleplayerContext world, TestServerContext server, BlockPos wall, String end) {
		for (int part = 0; part < 2; part++) {
			int p = part;
			server.runOnServer(s -> s.getPlayerList().getPlayers().getFirst().teleportTo(s.overworld(), wall.getX() + 8 + p * 16, wall.getY() - 8.5, wall.getZ() + 11.5, java.util.Set.of(), 180, 0, true));
			context.waitTicks(40);
			settle(context);
			shot(context, "fresh-blocks-" + (part + 1) + end);
		}
	}

	private static void hands(ClientGameTestContext context, TestServerContext server, String end) {
		// With the hud away the game does not draw the hand either, and neither in a picture of another size than the window.
		context.runOnClient(client -> client.gui.hud.toggle());
		server.runCommand("gamemode creative @a");
		server.runOnServer(s -> {
			ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
			BlockPos spawn = s.overworld().getRespawnData().pos().offset(-20, 0, 24);
			int y = s.overworld().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, spawn.getX(), spawn.getZ());
			player.getAbilities().flying = false;
			player.onUpdateAbilities();
			player.teleportTo(s.overworld(), spawn.getX() + 0.5, y, spawn.getZ() + 0.5, java.util.Set.of(), 30, 12, true);
		});
		settle(context);
		for (int i = 0; i < HELD.length; i++) {
			server.runCommand("item replace entity @a weapon.mainhand with minecraft:" + HELD[i]);
			context.waitTicks(14);
			String name = HELD[i].replaceAll("\\[.*", "");
			context.takeScreenshot("fresh-hand-" + name + end);
			if (i % 4 == 0) {
				context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_FRONT));
				context.waitTicks(4);
				context.takeScreenshot(TestScreenshotOptions.of("fresh-body-" + name + end).withSize(800, 450));
				context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
			}
		}
		context.runOnClient(client -> client.gui.hud.toggle());
	}

	/** The custom items as they lie in a pack, a page of the inventory at a time. */
	private static void icons(ClientGameTestContext context, TestServerContext server) {
		context.runOnClient(client -> client.gui.hud.toggle());
		server.runCommand("gamemode survival @a");
		server.runCommand("effect give @a resistance infinite 4 true");
		for (int page = 0; page < 6; page++) {
			int p = page;
			server.runOnServer(s -> {
				ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
				var all = List.copyOf(CustomItems.all());
				for (int i = 0; i < 36; i++) {
					// Far apart in the list, so that a page shows a bit of everything.
					player.getInventory().setItem(i, CustomItems.stack(all.get((p * 36 + i) * 53 % all.size()).id(), 1));
				}
			});
			context.waitTicks(10);
			context.getInput().pressKey(options -> options.keyInventory);
			context.waitTicks(10);
			context.takeScreenshot("fresh-icons-" + (page + 1));
			context.getInput().pressKey(com.mojang.blaze3d.platform.InputConstants.KEY_ESCAPE);
			context.waitTicks(5);
		}
	}

	/** Waits until everything that has come over is drawn. Far chunks of new country can take minutes, so it does not wait for all of them. */
	private static void settle(ClientGameTestContext context) {
		int still = 0;
		for (int i = 0; i < 60 && still < 4; i++) {
			context.waitTicks(10);
			still = context.computeOnClient(client -> client.levelRenderer.hasRenderedAllSections()) ? still + 1 : 0;
		}
	}

	private static void shot(ClientGameTestContext context, String name) {
		context.takeScreenshot(TestScreenshotOptions.of(name).withSize(1600, 900));
	}
}
