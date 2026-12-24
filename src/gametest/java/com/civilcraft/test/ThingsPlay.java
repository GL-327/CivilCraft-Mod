package com.civilcraft.test;

import com.civilcraft.items.CustomItems;
import com.civilcraft.stats.Mana;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.client.CameraType;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.animal.cow.Cow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * A row of things held and used as a player would use them, with pictures of the hand and of what each one does. A thing that does not do what
 * its text says is written down and fails the run at the end.
 */
abstract class ThingsPlay implements FabricClientGameTest {
	protected static final int GROUND = -60, APART = 64;

	private final List<String> problems = new ArrayList<>();
	private final String test;
	private final List<String> things;
	protected ClientGameTestContext context;
	protected TestServerContext server;
	/** Where the next thing is tried. It starts well outside the Capitol, where nobody may build. */
	protected int x = 256;

	/** @param test what {@code -Ptests} calls it and what its pictures begin with */
	ThingsPlay(String test, List<String> things) {
		this.test = test;
		this.things = things;
	}

	/** Tries one thing after another. */
	protected abstract void play();

	@Override
	public final void runTest(ClientGameTestContext context) {
		if (!TestClient.selected(test)) return;
		TestClient.quiet(context);
		this.context = context;

		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			server = world.getServer();
			world.getConnection().waitForChunksRender();
			for (String rule : new String[] {"spawn_mobs false", "advance_time false", "advance_weather false", "send_command_feedback false"}) {
				server.runCommand("gamerule " + rule);
			}
			server.runCommand("time set 3000");
			server.runCommand("gamemode survival @a");
			server.runCommand("effect give @a minecraft:resistance infinite 4 true");
			context.waitTicks(40);
			icons();
			play();
		}
		if (!problems.isEmpty()) {
			throw new AssertionError(test + ": " + String.join(" / ", problems));
		}
	}

	private void icons() {
		server.runOnServer(s -> {
			for (int i = 0; i < things.size(); i++) {
				player(s).getInventory().setItem(9 + i, CustomItems.stack(things.get(i), 1));
			}
		});
		context.waitTicks(10);
		context.getInput().pressKey(options -> options.keyInventory);
		context.waitTicks(10);
		shot("icons");
		context.getInput().pressKey(InputConstants.KEY_ESCAPE);
		context.waitTicks(5);
	}

	/** A fresh piece of the field, facing north, with the thing in the hand. */
	protected final void take(String id) {
		x += APART;
		stand(0, 0, 0);
		server.runOnServer(s -> {
			ServerPlayer player = player(s);
			player.getInventory().clearContent();
			player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
			player.getInventory().setItem(0, CustomItems.stack(id, 1));
			player.setHealth(player.getMaxHealth());
			Mana.restore(player, 10_000);
		});
		context.getInput().pressKey(options -> options.keyHotbarSlots[0]);
		context.waitTicks(24);
		shot(id + "-held");
	}

	protected final void give(int slot, ItemStack stack) {
		server.runOnServer(s -> player(s).getInventory().setItem(slot, stack.copy()));
	}

	protected final void fillBox(int dx, int dy, int z) {
		server.runOnServer(s -> {
			Container box = (Container) s.overworld().getBlockEntity(at(dx, dy, z));
			box.setItem(4, new ItemStack(Items.DIAMOND, 9));
			box.setItem(7, new ItemStack(Items.IRON_INGOT, 40));
			box.setItem(11, new ItemStack(Items.WHEAT, 64));
		});
	}

	protected final void cow(double dx, double z) {
		server.runCommand(String.format(Locale.ROOT, "summon minecraft:cow %.1f %d %.1f {PersistenceRequired:1b,attributes:[{id:\"minecraft:movement_speed\",base:0.01}]}", x + 0.5 + dx, GROUND, z + 0.5));
	}

	protected final void foe(double dx, double z, double speed) {
		server.runCommand(String.format(Locale.ROOT, "summon minecraft:husk %.1f %d %.1f {PersistenceRequired:1b,Health:900f,attributes:[{id:\"minecraft:max_health\",base:900.0},"
			+ "{id:\"minecraft:movement_speed\",base:%.2f}]}", x + 0.5 + dx, GROUND, z + 0.5, speed));
	}

	protected final int cows() {
		return server.computeOnServer(s -> s.overworld().getEntitiesOfClass(Cow.class, new AABB(at(0, 0, 0)).inflate(20)).size());
	}

	protected final BlockPos at(int dx, int dy, int z) {
		return new BlockPos(x + dx, GROUND + dy, z);
	}

	protected final void put(int dx, int dy, int z, String block) {
		server.runCommand("setblock " + (x + dx) + " " + (GROUND + dy) + " " + z + " minecraft:" + block);
	}

	protected final void fill(int x0, int y0, int z0, int x1, int y1, int z1, String block) {
		server.runCommand("fill " + (x + x0) + " " + (GROUND + y0) + " " + z0 + " " + (x + x1) + " " + (GROUND + y1) + " " + z1 + " minecraft:" + block);
	}

	protected final void stand(int dx, int z, int pitch) {
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d %.1f 180 %d", x + dx + 0.5, GROUND, z + 0.5, pitch));
		context.waitTicks(16);
	}

	protected final void use() {
		context.getInput().pressMouse(InputConstants.MOUSE_BUTTON_RIGHT);
	}

	protected final void shot(String name) {
		context.takeScreenshot(test + "-" + name);
	}

	/** The same moment from behind their back. */
	protected final void outside(String name) {
		context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_BACK));
		context.waitTicks(2);
		context.takeScreenshot(TestScreenshotOptions.of(test + "-" + name).withSize(1280, 720));
		context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
		context.waitTicks(1);
	}

	/** The same moment from ahead, looking back at them. */
	protected final void side(String name) {
		context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_FRONT));
		context.waitTicks(2);
		context.takeScreenshot(TestScreenshotOptions.of(test + "-" + name).withSize(1280, 720));
		context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
		context.waitTicks(1);
	}

	/** Turns them to a block of the field, where they stand. */
	protected final void face(int dx, int dy, int z) {
		server.runCommand(String.format(Locale.ROOT, "execute as @a at @s anchored eyes run tp @s ~ ~ ~ facing %.1f %.1f %.1f", x + dx + 0.5, GROUND + dy + 0.5, z + 0.5));
		context.waitTicks(6);
	}

	/** Looks at the middle of the top of a block. Whoever looks at the middle of a block in the ground from afar has the one before it in the way. */
	protected final void faceTop(int dx, int dy, int z) {
		server.runCommand(String.format(Locale.ROOT, "execute as @a at @s anchored eyes run tp @s ~ ~ ~ facing %.1f %.1f %.1f", x + dx + 0.5, GROUND + dy + 1.0, z + 0.5));
		context.waitTicks(6);
	}

	protected final Vec3 place() {
		return server.computeOnServer(s -> player(s).position());
	}

	protected static ServerPlayer player(MinecraftServer server) {
		return server.getPlayerList().getPlayers().getFirst();
	}

	protected final void expect(boolean fine, String otherwise) {
		if (!fine) {
			problems.add(otherwise);
			System.out.println("[" + test + "] PROBLEM " + otherwise);
		}
	}
}
