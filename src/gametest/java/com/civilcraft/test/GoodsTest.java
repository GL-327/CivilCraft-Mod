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
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.phys.Vec3;

/**
 * The sixteen things the houses of the Capitol make, each held and used once in an empty field, with pictures of the hand and of what
 * it does. {@code -Ptests=goods} runs it. A thing that does not do what its text says is written down and fails the run at the end.
 */
public class GoodsTest implements FabricClientGameTest {
	private static final List<String> ALL = List.of("handcar_whistle", "second_wind", "door_chalk", "key_to_the_city", "last_post", "spare_minute", "party_line",
		"closing_bell", "overdue_book", "small_change", "visitors_pass", "pocket_sky", "old_marrows_bell", "going_going_gone", "the_one_that_got_away", "warming_pan");
	private static final int GROUND = -60, APART = 64;

	private final List<String> problems = new ArrayList<>();
	private ClientGameTestContext context;
	private TestServerContext server;
	private int x;

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!TestClient.selected("goods")) return;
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
			handcar();
			flag();
			chalk();
			key();
			post();
			minute();
			line();
			effect("closing_bell", 5, 10, 24);
			effect("overdue_book", 5, 14, 40);
			effect("small_change", 5, 8, 16);
			effect("visitors_pass", 1, 14, 30);
			sky();
			marrow();
			blows("going_going_gone");
			blows("the_one_that_got_away");
			pan();
		}
		if (!problems.isEmpty()) {
			throw new AssertionError("goods: " + String.join(" / ", problems));
		}
	}

	/** All of them side by side in the pack. */
	private void icons() {
		server.runOnServer(s -> {
			ServerPlayer player = player(s);
			for (int i = 0; i < ALL.size(); i++) {
				player.getInventory().setItem(9 + i, CustomItems.stack(ALL.get(i), 1));
			}
		});
		context.waitTicks(10);
		context.getInput().pressKey(options -> options.keyInventory);
		context.waitTicks(10);
		shot("icons");
		context.getInput().pressKey(InputConstants.KEY_ESCAPE);
		context.waitTicks(5);
	}

	private void handcar() {
		take("handcar_whistle", 0);
		Vec3 before = place();
		use();
		context.waitTicks(16);
		outside("handcar_whistle-start");
		context.waitTicks(40);
		outside("handcar_whistle-ride");
		shot("handcar_whistle-seat");
		expect(place().distanceTo(before) > 8, "the handcar only went " + round(place().distanceTo(before)) + " blocks");
		context.waitTicks(120);
	}

	private void flag() {
		take("second_wind", 0);
		Vec3 before = place();
		use();
		context.waitTicks(14);
		outside("second_wind-planted");
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 14.5 180 0", x + 0.5, GROUND));
		context.waitTicks(20);
		use();
		context.waitTicks(6);
		shot("second_wind-back");
		context.waitTicks(10);
		expect(place().distanceTo(before) < 3, "the flag left its owner " + round(place().distanceTo(before)) + " blocks away");
	}

	private void chalk() {
		take("door_chalk", 0);
		for (int side = 0; side <= 20; side += 20) {
			server.runCommand(String.format(Locale.ROOT, "fill %d %d -4 %d %d -4 minecraft:stone_bricks", x - 4 + side, GROUND, x + 4 + side, GROUND + 5));
		}
		stand(x, 0, 0);
		use();
		context.waitTicks(16);
		shot("door_chalk-first");
		stand(x + 20, 0, 0);
		server.runOnServer(s -> Mana.restore(player(s), 10_000));
		use();
		context.waitTicks(40);
		shot("door_chalk-open");
		context.getInput().holdKeyFor(options -> options.keyUp, 34);
		context.waitTicks(16);
		shot("door_chalk-through");
		expect(place().x < x + 10, "walking into the chalk door led to " + round(place().x - x) + " and not to the other one");
	}

	private void key() {
		take("key_to_the_city", 0);
		use();
		context.waitTicks(12);
		shot("key_to_the_city-turns");
		context.waitTicks(40);
		shot("key_to_the_city-open");
		outside("key_to_the_city-outside");
	}

	private void post() {
		take("last_post", 0);
		server.runCommand("item replace entity @a weapon.offhand with minecraft:diamond 5");
		context.waitTicks(4);
		use();
		context.waitTicks(12);
		shot("last_post-menu");
		// Nobody else is online here, so there may be no menu, and then the escape key would stop the game.
		context.runOnClient(client -> client.player.closeContainer());
		context.waitTicks(6);
	}

	private void minute() {
		take("spare_minute", 0);
		BlockPos crop = new BlockPos(x, GROUND, -2);
		server.runCommand(String.format(Locale.ROOT, "fill %d %d -4 %d %d -1 minecraft:farmland[moisture=7]", x - 2, GROUND - 1, x + 2, GROUND - 1));
		server.runCommand(String.format(Locale.ROOT, "fill %d %d -4 %d %d -1 minecraft:wheat[age=0]", x - 2, GROUND, x + 2, GROUND));
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 180 33", x + 0.5, GROUND));
		context.waitTicks(10);
		use();
		context.waitTicks(30);
		shot("spare_minute-turning");
		context.waitTicks(50);
		shot("spare_minute-after");
		int age = server.computeOnServer(s -> {
			var state = s.overworld().getBlockState(crop);
			return state.getBlock() instanceof CropBlock wheat ? wheat.getAge(state) : -1;
		});
		System.out.println("[goods] the wheat is " + age + " old after a spare minute");
		expect(age > 0, "a spare minute did nothing for the wheat");
	}

	private void line() {
		take("party_line", 0);
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 180 -4", x + 0.5, GROUND));
		context.waitTicks(5);
		use();
		context.waitTicks(20);
		shot("party_line-light");
	}

	private void sky() {
		take("pocket_sky", 5);
		use();
		context.waitTicks(30);
		shot("pocket_sky-inside");
		outside("pocket_sky-outside");
		context.waitTicks(50);
		outside("pocket_sky-stars");
		context.waitTicks(150);
	}

	private void marrow() {
		take("old_marrows_bell", 5);
		use();
		context.waitTicks(10);
		shot("old_marrows_bell-rises");
		context.waitTicks(6);
		shot("old_marrows_bell-rider");
		outside("old_marrows_bell-runs");
		context.waitTicks(10);
		outside("old_marrows_bell-gone");
		context.waitTicks(60);
	}

	private void blows(String id) {
		take(id, 0);
		server.runCommand(foe(x + 0.5, -2.2));
		context.waitTicks(10);
		for (int i = 1; i <= 3; i++) {
			context.getInput().pressMouse(InputConstants.MOUSE_BUTTON_LEFT);
			context.waitTicks(5);
			shot(id + "-hit" + i);
			// A mace is slow, and a blow before it is ready again counts for next to nothing.
			context.waitTicks(28);
		}
	}

	private void pan() {
		take("warming_pan", 0);
		server.runOnServer(s -> player(s).setHealth(6));
		context.getInput().holdKey(options -> options.keyShift);
		context.waitTicks(4);
		use();
		context.waitTicks(6);
		context.getInput().releaseKey(options -> options.keyShift);
		context.waitTicks(24);
		outside("warming_pan-sits");
		shot("warming_pan-fire");
		context.waitTicks(50);
		float health = server.computeOnServer(s -> player(s).getHealth());
		System.out.println("[goods] breakfast left them at " + health);
		expect(health > 6.5f, "breakfast healed nothing");
	}

	/** One use with enemies ahead and two pictures of it. */
	private void effect(String id, int foes, int first, int second) {
		take(id, foes);
		use();
		context.waitTicks(first);
		shot(id + "-first");
		context.waitTicks(second - first);
		shot(id + "-second");
		outside(id + "-outside");
		context.waitTicks(60);
	}

	/** A fresh piece of the field, facing north, with the thing in the hand and enemies seven blocks ahead. */
	private void take(String id, int foes) {
		x += APART;
		server.runCommand("kill @e[type=minecraft:husk]");
		stand(x, 0, 0);
		server.runOnServer(s -> {
			ServerPlayer player = player(s);
			player.getInventory().clearContent();
			player.getInventory().setItem(0, CustomItems.stack(id, 1));
			player.setHealth(player.getMaxHealth());
			Mana.restore(player, 10_000);
		});
		context.getInput().pressKey(options -> options.keyHotbarSlots[0]);
		for (int i = 0; i < foes; i++) {
			server.runCommand(foe(x + 0.5 + (i - (foes - 1) / 2.0) * 2, -7 - (i % 2) * 2));
		}
		context.waitTicks(24);
		shot(id + "-held");
	}

	private static String foe(double x, double z) {
		return String.format(Locale.ROOT, "summon minecraft:husk %.1f %d %.1f {PersistenceRequired:1b,Health:900f,attributes:[{id:\"minecraft:max_health\",base:900.0},"
			+ "{id:\"minecraft:movement_speed\",base:0.02}]}", x, GROUND, z);
	}

	private void stand(int x, int z, int pitch) {
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d %.1f 180 %d", x + 0.5, GROUND, z + 0.5, pitch));
		context.waitTicks(16);
	}

	private void use() {
		context.getInput().pressMouse(InputConstants.MOUSE_BUTTON_RIGHT);
	}

	/** What they see themselves. The game draws the hand only in a picture as big as the window. */
	private void shot(String name) {
		context.takeScreenshot("goods-" + name);
	}

	/** The same moment from behind their back. */
	private void outside(String name) {
		context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_BACK));
		context.waitTicks(2);
		context.takeScreenshot(TestScreenshotOptions.of("goods-" + name).withSize(1280, 720));
		context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
		context.waitTicks(1);
	}

	private Vec3 place() {
		return server.computeOnServer(s -> player(s).position());
	}

	private static ServerPlayer player(MinecraftServer server) {
		return server.getPlayerList().getPlayers().getFirst();
	}

	private void expect(boolean fine, String otherwise) {
		if (!fine) {
			problems.add(otherwise);
			System.out.println("[goods] PROBLEM " + otherwise);
		}
	}

	private static long round(double value) {
		return Math.round(value);
	}
}
