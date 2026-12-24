package com.civilcraft.test;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.gui.MenuCompass;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.auction.AuctionHouse;
import com.civilcraft.tutorial.TutorialPeek;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.capitol.pass.CityPass;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Gates;
import com.civilcraft.world.labs.Door;
import com.civilcraft.world.labs.Doors;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.function.Function;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.world.TestWorldSave;
import net.fabricmc.fabric.api.client.message.v1.ClientReceiveMessageEvents;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

/**
 * Plays the new player tutorial from the first join to the last line, the way a player does: sneaking with the key, clicking in the
 * open screen, hitting and using what stands there and walking up to things, with a teleport only for the long way between them.
 * Nothing here raises a step's signal. {@code -Ptests=tutorial} plays it twice, on a keyboard and then as the server treats a
 * Bedrock player, and tries what goes wrong on the way: leaving and joining, dying, wandering off, stopping, going back and ending it.
 * {@code tutorial-java} and {@code tutorial-bedrock} play one of the two.
 *
 * <p>Each step leaves two pictures, {@code tutorial-NN-<step>-1} as it begins and {@code -2} as it ends, and one line with how long
 * it took and what the player was told. A step that is not over in thirty seconds is printed as STUCK and passed over.
 */
public class TutorialPlayTest implements FabricClientGameTest {
	/** Thirty seconds. */
	private static final int STUCK_TICKS = 600;
	private static final int FLOOR = -60;
	private static final double EYE = 1.62;
	/** How every line of the walk begins in chat. */
	private static final String PREFIX = "[Tutorial]";
	private static final Pattern PRICE = Pattern.compile("Price: ([\\d.,]+)");
	private static final int LEFT = InputConstants.MOUSE_BUTTON_LEFT;
	private static final int RIGHT = InputConstants.MOUSE_BUTTON_RIGHT;
	/** The marks where the walk puts something up. */
	private static final String[] SPOTS = {"practice_yard.bounty_board", "practice_yard.fight_centre", "doorway_hall.ring_mount"};

	private final List<String> chat = new ArrayList<>();
	private final List<String> problems = new ArrayList<>();
	private final Set<String> played = new HashSet<>();
	private ClientGameTestContext context;
	private TestSingleplayerContext world;
	private TestServerContext server;
	private String pictures = "tutorial";
	/** Whether the server takes this client for a Bedrock one. */
	private boolean phone;
	/** How many boss bars there were before the walk. The map in the corner is drawn with one. */
	private int bars;
	private int heard;
	/** What the walk said last. */
	private String line = "";

	@Override
	public void runTest(ClientGameTestContext given) {
		boolean both = TestClient.selected("tutorial");
		boolean onKeyboard = both || TestClient.selected("tutorial-java");
		boolean onPhone = both || TestClient.selected("tutorial-bedrock");
		if (!onKeyboard && !onPhone) return;
		context = given;
		TestClient.quiet(context);
		ClientReceiveMessageEvents.GAME.register((message, overlay) -> {
			if (!overlay) {
				synchronized (chat) {
					chat.add(message.getString());
				}
			}
		});
		boolean onJoin = Config.get().tutorialOnJoin;
		UUID[] id = new UUID[1];
		try {
			// The site has to stand before anybody is shown round it, so the first visit is only for the builders.
			Config.get().tutorialOnJoin = false;
			world = context.worldBuilder().adjustSettings(settings -> settings.setAllowCommands(false)).create();
			server = world.getServer();
			id[0] = on(ServerPlayer::getUUID);
			buildTheCapitol();
			int[] before = boxes();
			long purse = on(TutorialPlayTest::earned);
			bars = bossBars();
			Config.get().tutorialOnJoin = true;
			if (onKeyboard) {
				rejoin();
				context.waitTicks(40);
				expect(!step().isEmpty(), "the walk begins by itself on a first join");
				walk();
				leavesNothingBehind(before, purse);
				theGuide();
				endItInTheMiddle();
			}
			if (onPhone) {
				phone = true;
				pictures = "tutorial-bedrock";
				Config.get().platformOverrides.put(id[0].toString(), "bedrock");
				if (onKeyboard) {
					command("tutorial restart");
				} else {
					rejoin();
				}
				context.waitTicks(40);
				expect(!step().isEmpty(), "the walk begins for a Bedrock player");
				walk();
				leavesNothingBehind(before, purse);
			}
		} catch (RuntimeException | AssertionError e) {
			problem("the test itself stopped: " + e);
			e.printStackTrace(System.out);
			context.takeScreenshot(pictures + "-stopped");
		} finally {
			Config.get().tutorialOnJoin = onJoin;
			if (id[0] != null) {
				Config.get().platformOverrides.remove(id[0].toString());
			}
			// Building the Capitol writes the settings down as they were then.
			Config.save();
			if (world != null) {
				world.close();
			}
		}
		System.out.println("[tutorial] " + (problems.isEmpty() ? "everything went through" : problems.size() + " problems"));
		problems.forEach(problem -> System.out.println("[tutorial] PROBLEM " + problem));
		if (!problems.isEmpty()) {
			throw new AssertionError(problems.size() + " problems in the tutorial, the first: " + problems.getFirst());
		}
	}

	// the walk

	/** Plays every step until the walk is over and tries what goes wrong on the way too. */
	private void walk() {
		List<String> ids = TutorialPeek.ids();
		Set<String> tried = new HashSet<>();
		played.clear();
		for (int guard = 0; guard < ids.size() * 3; guard++) {
			String step = step();
			int number = ids.indexOf(step) + 1;
			if (number == 0) {
				List<String> missed = ids.stream().filter(each -> !played.contains(each)).toList();
				// On a phone they go home from the second disc.
				expect(phone || missed.isEmpty(), "every step has its turn, without one: " + missed);
				return;
			}
			if (tried.add(step)) {
				tryOn(step);
				continue;
			}
			play(number, step);
		}
		problem("the walk goes round in circles, now at " + step());
	}

	private void play(int number, String step) {
		long began = now();
		played.add(step);
		context.waitTicks(12);
		picture(number, step, "1");
		told();
		// A step that something was tried on has said its line before.
		String told = line;
		String hotbar = overlay();
		if (!on(TutorialPeek::found)) {
			problem(step + " did not find its place and points at the middle of the Capitol");
		}
		boolean over = false;
		for (int round = 0; !over && now() - began < STUCK_TICKS; round++) {
			act(step, round);
			over = left(step, 30);
		}
		picture(number, step, "2");
		double seconds = (now() - began) / 20.0;
		System.out.println(String.format(Locale.ROOT, "[tutorial] %s %02d %-13s %5.1fs  told: %s  hotbar: %s", over ? "ok   " : "STUCK", number, step, seconds, told, hotbar));
		if (over) {
			return;
		}
		problem(String.format(Locale.ROOT, "STUCK at %02d %s after %.1fs, %s, looking at %s, screen %s", number, step, seconds, on(TutorialPeek::describe), crosshair(), title()));
		closeScreen();
		command("tutorial skip");
		if (!left(step, 200)) {
			throw new AssertionError(step + " cannot even be passed over with /tutorial skip");
		}
	}

	/** Does what the step asks for, once. */
	private void act(String step, int round) {
		if (on(TutorialPeek::walks)) {
			walkUp(step, round);
			return;
		}
		if (step.equals("copy_home") && round == 0 && homeByTunnel()) {
			return;
		}
		if (on(TutorialPeek::reads)) {
			closeScreen();
			context.getInput().holdKeyFor(options -> options.keyShift, 4);
			return;
		}
		switch (step) {
			case "hub" -> openMenu();
			case "stats", "skills", "orders", "research" -> openPage(on(TutorialPeek::page));
			case "store" -> {
				face(place(), 0);
				press(RIGHT);
				context.waitTicks(10);
			}
			case "map" -> {
				// The mark is the near edge of the table.
				look(place().add(0, 0.2, -1), true);
				context.waitTicks(3);
				press(RIGHT);
				context.waitTicks(10);
			}
			case "bounty_use" -> {
				face(place(), 0);
				press(phone ? LEFT : RIGHT);
				context.waitTicks(10);
				click("The Overdue Form");
			}
			case "bounty_fight" -> {
				face(place(), 0);
				for (int hit = 0; hit < 8 && step().equals(step); hit++) {
					// On a phone the same tap may arrive as a use.
					press(phone ? RIGHT : LEFT);
					context.waitTicks(10);
				}
			}
			case "auction_use" -> buy();
			case "door_mend" -> mend();
			case "door_through" -> goThrough(round);
			default -> context.waitTicks(20);
		}
	}

	/** Walks the last few blocks with the key held down. Where no straight way leads there, or on a second try, it stands them beside it. */
	private void walkUp(String step, int round) {
		closeScreen();
		Vec3 to = place();
		double reach = on(TutorialPeek::reach);
		Vec3 from = round > 0 ? null : on(player -> stand(player.level(), to, Math.max(4, reach + 1), 8, true));
		if (from == null) {
			Vec3 beside = on(player -> stand(player.level(), to, 0, reach - 0.4, false));
			put(beside == null ? to : beside, to);
			return;
		}
		put(from, to);
		context.waitTicks(10);
		walkTowards(to, 80, () -> step().equals(step));
	}

	private void walkTowards(Vec3 to, int ticks, BooleanSupplier on) {
		context.getInput().holdKey(options -> options.keyUp);
		for (int walked = 0; walked < ticks && on.getAsBoolean(); walked += 2) {
			look(to, true);
			context.waitTicks(2);
		}
		context.getInput().releaseKey(options -> options.keyUp);
	}

	/** On a keyboard the compass is used on the air and on a phone on the ground, since a tap on the air reaches no server. */
	private void openMenu() {
		closeScreen();
		context.getInput().pressKey(options -> options.keyHotbarSlots[MenuCompass.SLOT]);
		context.waitTicks(3);
		float yaw = context.computeOnClient(client -> client.player.getYRot());
		context.getInput().lookAt(yaw, phone ? 80 : -60);
		context.waitTicks(3);
		press(RIGHT);
		context.waitTicks(10);
	}

	private void openPage(@Nullable String page) {
		if (page != null && slot(page) < 0) {
			openMenu();
		}
		click(page);
	}

	private void buy() {
		if (phone) {
			openPage("auction house");
		} else {
			face(place(), 0);
			press(RIGHT);
		}
		context.waitTicks(10);
		String title = title();
		if (title == null || !title.contains("practice")) {
			problem("the auction house of the walk did not open but " + title);
			return;
		}
		context.takeScreenshot(pictures + "-auction-list");
		expect(on(TutorialPeek::coins) == 500, "there are 500 practice coins to spend");
		clickSlot(affordable());
		context.takeScreenshot(pictures + "-auction-lot");
		click("Buy for");
		click("Confirm");
	}

	/** Every loose piece by hand: with the part held on a keyboard, and with an empty hand on a phone and for a part that was thrown away. */
	private void mend() {
		closeScreen();
		Vec3 mount = place();
		approach(mount);
		AABB ring = box(mount, 16, 3);
		if (ring == null) {
			problem("no practice ring stands near the doorway");
			return;
		}
		face(ring.getBottomCenter(), 3);
		if (!phone) {
			fit("Practice ring segment");
			// One of them was thrown away.
			fitByHand(1);
			fit("Practice aperture leaf");
		}
		fitByHand(14);
	}

	private void fit(String part) {
		for (int piece = 0; piece < 10 && step().equals("door_mend") && hold(part); piece++) {
			press(RIGHT);
			context.waitTicks(6);
		}
	}

	private void fitByHand(int pieces) {
		for (int piece = 0; piece < pieces && step().equals("door_mend"); piece++) {
			int free = emptySlot();
			context.getInput().pressKey(options -> options.keyHotbarSlots[free]);
			context.waitTicks(3);
			press(RIGHT);
			context.waitTicks(6);
		}
	}

	/** On a keyboard they walk and jump through the ring. On a phone they stand beside it and wait to be taken along. */
	private void goThrough(int round) {
		closeScreen();
		Vec3 mount = place();
		if (phone) {
			if (round == 0) {
				Vec3 beside = on(player -> stand(player.level(), mount, 1.5, 3, false));
				put(beside == null ? mount : beside, mount);
			}
			context.waitTicks(40);
			return;
		}
		// The lights take about five seconds to settle.
		for (int waited = 0; waited < 160 && !on(player -> carries()); waited += 5) {
			context.waitTicks(5);
		}
		Vec3 axis = on(player -> {
			Door door = Capitol.doorwayDoor();
			return door == null ? new Vec3(0, 0, 1) : door.axis().normalize();
		});
		for (double side : new double[] {4, -4}) {
			Vec3 before = mount.add(axis.scale(side));
			Vec3 from = on(player -> stand(player.level(), before, 0, 1.2, false));
			if (from == null) {
				continue;
			}
			put(from, mount);
			context.waitTicks(10);
			context.getInput().holdKey(options -> options.keyJump);
			walkTowards(mount.add(axis.scale(-side)), 60, () -> on(player -> Copies.of(player.level()) == null));
			context.getInput().releaseKey(options -> options.keyJump);
			if (left("door_through", 100)) {
				return;
			}
		}
	}

	/** The tunnel in the middle of the copy has a button that takes them home. False when none was found to click. */
	private boolean homeByTunnel() {
		closeScreen();
		BlockPos sill = on(player -> {
			Copy copy = Copies.of(player.level());
			return copy == null ? null : Gates.threshold(CopyWorlds.sites(copy).arrival());
		});
		if (sill == null) {
			return false;
		}
		put(new Vec3(sill.getX() + 0.5, sill.getY(), sill.getZ() - 2.5), new Vec3(sill.getX() + 0.5, sill.getY() + 1.6, sill.getZ() + 3));
		context.waitTicks(30);
		context.takeScreenshot(pictures + "-try-home-early");
		context.getInput().holdKeyFor(options -> options.keyUp, 24);
		context.waitTicks(60);
		return on(player -> Copies.of(player.level()) == null);
	}

	private static boolean carries() {
		Door door = Capitol.doorwayDoor();
		return door != null && Doors.carries(Tasks.server().overworld(), door);
	}

	// what goes wrong on the way

	private void tryOn(String step) {
		if (phone) {
			if (step.equals("copy_disc_2")) {
				homeEarly();
			}
			return;
		}
		switch (step) {
			case "skills_read" -> leaveAndJoin(step);
			case "gear" -> die(step);
			case "bounty_walk" -> wanderOff(step);
			case "factions" -> stopAndCarryOn(step);
			case "government" -> goBackAndOn(step);
			case "door_mend" -> {
				leaveAndJoin(step);
				die(step);
				throwOneAway();
			}
			case "copy_disc_3" -> leaveAndJoin(step);
			default -> {
			}
		}
	}

	private void leaveAndJoin(String step) {
		context.waitTicks(20);
		int[] parts = on(TutorialPeek::parts);
		told();
		rejoin();
		boolean said = false;
		// A copy is opened afresh before they are put back in it.
		for (int waited = 0; waited < 600 && !said; waited += 10) {
			context.waitTicks(10);
			said = !told().isBlank();
		}
		expect(said, "after joining the step is said again");
		expect(step().equals(step), "after leaving and joining at " + step + " they are at " + step());
		expect(Arrays.equals(parts, on(TutorialPeek::parts)), "after joining they carry " + Arrays.toString(on(TutorialPeek::parts)) + " practice parts and had " + Arrays.toString(parts));
		context.takeScreenshot(pictures + "-try-joined-at-" + step);
	}

	/** Dying asks what to do with real things only. The menu's compass and the practice parts are not worth a question. */
	private void die(String step) {
		context.waitTicks(20);
		String carried = on(player -> {
			StringBuilder out = new StringBuilder();
			for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
				ItemStack stack = player.getInventory().getItem(slot);
				if (!stack.isEmpty() && !MenuCompass.is(stack) && !stack.getHoverName().getString().startsWith("Practice ")) {
					out.append(out.isEmpty() ? "" : ", ").append(stack.getHoverName().getString()).append(" in slot ").append(slot);
				}
			}
			return out.toString();
		});
		boolean real = !carried.isEmpty();
		int[] parts = on(TutorialPeek::parts);
		told();
		server.runCommand("kill @a");
		context.waitTicks(80);
		context.takeScreenshot(pictures + "-try-died-at-" + step);
		String title = title();
		expect(real == (title != null), "waking with " + (real ? "real things (" + carried + ")" : "nothing of their own") + " lost shows " + (title == null ? "no question" : title));
		if (title != null) {
			click("Pay to keep everything");
			context.waitTicks(20);
		}
		closeScreen();
		context.waitTicks(20);
		expect(step().equals(step), "after dying at " + step + " they are at " + step());
		expect(Arrays.equals(parts, on(TutorialPeek::parts)), "after dying they carry " + Arrays.toString(on(TutorialPeek::parts)) + " practice parts and had " + Arrays.toString(parts));
		expect(on(TutorialPeek::dropped) == 0, "no practice part lies on the ground");
	}

	private void throwOneAway() {
		expect(hold("Practice ring segment"), "the practice parts lie in the hotbar");
		context.getInput().pressKey(options -> options.keyDrop);
		context.waitTicks(10);
		expect(on(TutorialPeek::parts)[0] == 7 && on(TutorialPeek::dropped) == 0, "a practice part that is thrown away is gone for everybody");
	}

	private void wanderOff(String step) {
		on(player -> {
			ServerLevel level = player.level();
			BlockPos far = Capitol.center().offset(Capitol.radius() + 200, 0, 0);
			level.getChunk(far);
			player.teleportTo(level, far.getX() + 0.5, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, far.getX(), far.getZ()), far.getZ() + 0.5, Set.of(), 0, 0, true);
			return null;
		});
		context.waitTicks(60);
		String way = overlay();
		context.takeScreenshot(pictures + "-try-wandered-off");
		expect(way.contains("Walk back to the Capitol") && way.contains("blocks"), "somebody far off is told the way back, the hotbar says: " + way);
		command("tutorial");
		context.waitTicks(10);
		context.takeScreenshot(pictures + "-try-menu");
		expect(click("Take me there"), "/tutorial has a button that takes them back");
		boolean back = false;
		for (int waited = 0; waited < 240 && !back; waited += 10) {
			context.waitTicks(10);
			back = on(player -> player.blockPosition().closerThan(Capitol.center(), Capitol.radius()));
		}
		expect(back, "the button brings them back to the Capitol");
		expect(step().equals(step), "they are still at " + step + " and not at " + step());
	}

	private void stopAndCarryOn(String step) {
		command("tutorial stop");
		context.waitTicks(20);
		expect(step().equals("paused"), "/tutorial stop stops the walk, now " + step());
		command("tutorial");
		context.waitTicks(10);
		context.takeScreenshot(pictures + "-try-stopped");
		expect(click("Carry on"), "/tutorial has a button to carry on");
		context.waitTicks(20);
		expect(step().equals(step), "it carries on at " + step + " and not at " + step());
	}

	private void goBackAndOn(String step) {
		List<String> ids = TutorialPeek.ids();
		command("tutorial back");
		context.waitTicks(20);
		expect(step().equals(ids.get(ids.indexOf(step) - 1)), "/tutorial back from " + step + " goes to " + step());
		command("tutorial next");
		context.waitTicks(20);
		expect(step().equals(step), "/tutorial next comes on to " + step() + " again");
	}

	/** Somebody who does not want to see the rest takes the tunnel in the middle. */
	private void homeEarly() {
		expect(homeByTunnel(), "the tunnel in the copy has a way home");
		context.waitTicks(30);
		expect(step().equals("finish") || step().equals("done"), "home before the last disc ends the walk well, now " + step());
	}

	private void endItInTheMiddle() {
		command("tutorial");
		context.waitTicks(10);
		expect(click("The doorway"), "/tutorial starts one part of the walk again");
		context.waitTicks(20);
		expect(step().equals("door_desk"), "that part begins at the desk and not at " + step());
		for (int guard = 0; guard < 6 && !step().equals("door_mend") && !step().isEmpty(); guard++) {
			play(TutorialPeek.ids().indexOf(step()) + 1, step());
		}
		context.waitTicks(20);
		command("endciviltutorial");
		context.waitTicks(30);
		context.takeScreenshot(pictures + "-try-ended");
		expect(step().equals("ended"), "the command ends it, now " + step());
		expect(Arrays.equals(on(TutorialPeek::parts), new int[2]), "the practice parts are taken back");
		expect(box(mark("doorway_hall.ring_mount"), 16, 3) == null, "the practice ring is gone");
		chatted();
		command("endciviltutorial");
		context.waitTicks(10);
		expect(chatted().isBlank(), "the command says nothing to somebody who is not on the walk");
	}

	private void theGuide() {
		chatted();
		command("guide");
		context.waitTicks(10);
		context.takeScreenshot(pictures + "-guide");
		boolean found = click("Copies");
		for (int page = 0; !found && page < 6 && click("Next page"); page++) {
			context.waitTicks(10);
			found = click("Copies");
		}
		expect(found, "/guide opens a page of topics");
		context.waitTicks(10);
		expect(chatted().contains("Copies"), "a topic is written in chat");
		command("guide mining licence");
		context.waitTicks(10);
		expect(chatted().contains("The Mining Licence"), "a topic can be asked for by name");
		context.takeScreenshot(pictures + "-guide-topic");
	}

	private void leavesNothingBehind(int[] before, long purse) {
		context.waitTicks(20);
		expect(step().equals("done"), "the walk ends as done and not as " + step());
		expect(on(TutorialPeek::coins) == 0, "no practice coins are left");
		expect(Arrays.equals(on(TutorialPeek::parts), new int[2]), "no practice parts are left in the pack");
		expect(on(TutorialPeek::dropped) == 0, "no practice parts lie about");
		expect(on(player -> AuctionHouse.activeCount(player.getUUID())) == 0, "nothing of the practice is up for sale in the real auction house");
		long after = on(TutorialPlayTest::earned);
		System.out.println("[tutorial] purse before " + purse + " and after " + after);
		// Only the price of dying may have changed it.
		expect(after <= purse, "the practice coins stay out of the real purse, which went from " + purse + " to " + after);
		expect(bossBars() <= bars, "no boss bar stays: " + bossBars() + " and there were " + bars);
		int[] left = boxes();
		expect(Arrays.equals(before, left), "nothing of the walk is left standing: " + Arrays.toString(left) + " click boxes at the yard and the ring, before it " + Arrays.toString(before));
		String hotbar = overlay();
		expect(!hotbar.contains("blocks ahead") && !hotbar.contains("blocks behind"), "the line over the hotbar lets go: " + hotbar);
		expect(on(player -> player.level() == Tasks.server().overworld()), "they are home from the copy");
	}

	// the world

	private void buildTheCapitol() {
		world.getConnection().waitForChunksRender();
		for (String each : new String[] {"gamerule advance_time false", "gamerule spawn_mobs false", "gamerule immediate_respawn true", "gamerule send_command_feedback false", "time set noon",
			"gamemode spectator @a", "tp @a 0 " + FLOOR + " 0 0 0"}) {
			server.runCommand(each);
		}
		context.waitTicks(20);
		asAdmin("cca capitol set");
		asAdmin("cca capitol build");
		for (int waited = 0; waited < 4000 && !on(player -> Capitol.isDesigned() && Capitol.doorwayDoor() != null); waited += 20) {
			context.waitTicks(20);
		}
		if (!on(player -> Capitol.isDesigned() && Capitol.doorwayDoor() != null)) {
			throw new AssertionError("the Capitol was not finished in 200 seconds");
		}
		server.runCommand("gamemode survival @a");
		on(player -> {
			BlockPos spawn = Capitol.center();
			player.teleportTo(player.level(), spawn.getX() + 0.5, spawn.getY(), spawn.getZ() + 0.5, Set.of(), 0, 0, true);
			return null;
		});
		context.waitTicks(40);
		world.getConnection().waitForChunksRender();
	}

	private void asAdmin(String command) {
		server.runOnServer(s -> {
			ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
			s.getPlayerList().op(player.nameAndId());
			try {
				s.getCommands().performPrefixedCommand(player.createCommandSourceStack(), command);
			} finally {
				s.getPlayerList().deop(player.nameAndId());
			}
		});
	}

	/** Leaves the world and joins it again, which starts the server afresh too. */
	private void rejoin() {
		TestWorldSave save = world.getWorldSave();
		world.close();
		world = null;
		world = save.open();
		server = world.getServer();
		world.getConnection().waitForChunksRender();
	}

	private Vec3 mark(String name) {
		return on(player -> {
			Capitol.Marker marker = Capitol.marker(name);
			return Vec3.atBottomCenterOf(marker == null ? Capitol.center() : marker.pos());
		});
	}

	/** The step's place, on the ground when it has no height of its own. */
	private Vec3 place() {
		return on(player -> {
			double[] at = TutorialPeek.place(player);
			if (at == null) {
				return player.position();
			}
			if (Double.isNaN(at[1])) {
				BlockPos column = BlockPos.containing(at[0], 0, at[2]);
				player.level().getChunk(column);
				at[1] = player.level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column.getX(), column.getZ());
			}
			return new Vec3(at[0], at[1], at[2]);
		});
	}

	/** A cell to stand in between two distances of a spot, as far out as there is one. {@code clear} asks for a straight way to it as well. */
	private static @Nullable Vec3 stand(ServerLevel level, Vec3 spot, double near, double far, boolean clear) {
		Vec3 best = null;
		double bestAway = -1;
		int reach = (int) Math.ceil(far);
		BlockPos middle = BlockPos.containing(spot);
		for (int dy : new int[] {0, 1, -1, 2, -2}) {
			for (int dx = -reach; dx <= reach; dx++) {
				for (int dz = -reach; dz <= reach; dz++) {
					BlockPos feet = middle.offset(dx, dy, dz);
					Vec3 at = Vec3.atBottomCenterOf(feet);
					double away = Math.hypot(at.x - spot.x, at.z - spot.z);
					if (away >= near && away <= far && away > bestAway + 0.01 && free(level, feet) && (!clear || clear(level, at, spot))) {
						best = at;
						bestAway = away;
					}
				}
			}
			if (best != null) {
				return best;
			}
		}
		return null;
	}

	/** Room for somebody with something to stand on, a carpet or a path included. */
	private static boolean free(ServerLevel level, BlockPos feet) {
		double floor = top(level, feet.below());
		return floor >= 0.5 && floor <= 1 && top(level, feet) <= 0.2 && top(level, feet.above()) == 0;
	}

	private static double top(ServerLevel level, BlockPos at) {
		VoxelShape shape = level.getBlockState(at).getCollisionShape(level, at);
		return shape.isEmpty() ? 0 : shape.max(Direction.Axis.Y);
	}

	/** Nothing in the way at the knee or at the eye. What is hit close to the spot is the thing itself. */
	private static boolean clear(ServerLevel level, Vec3 from, Vec3 spot) {
		for (double up : new double[] {0.4, EYE}) {
			Vec3 to = new Vec3(spot.x, from.y + up, spot.z);
			BlockHitResult hit = level.clip(new ClipContext(from.add(0, up, 0), to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
			if (hit.getType() != HitResult.Type.MISS && hit.getLocation().distanceTo(to) > 1.5) {
				return false;
			}
		}
		return true;
	}

	/** Sets the player down with their face to something. */
	private void put(Vec3 at, Vec3 facing) {
		float yaw = (float) Math.toDegrees(Math.atan2(-(facing.x - at.x), facing.z - at.z));
		on(player -> player.teleportTo(player.level(), at.x, at.y, at.z, Set.of(), yaw, 0, true));
		context.waitTicks(4);
	}

	/** The client only knows what stands near it. */
	private void approach(Vec3 spot) {
		if (on(player -> player.position().distanceTo(spot)) < 10) {
			return;
		}
		Vec3 beside = on(player -> stand(player.level(), spot, 2, 7, false));
		put(beside == null ? spot : beside, spot);
		context.waitTicks(30);
	}

	/** Stands before a thing and aims at it: at whatever there takes a click, or at its block when nothing does. */
	private void face(Vec3 spot, float width) {
		closeScreen();
		approach(spot);
		AABB found = box(spot, 2.5, width);
		AABB aim = found == null ? new AABB(BlockPos.containing(spot)) : found;
		Vec3 before = on(player -> sight(player.level(), aim));
		put(before == null ? spot : before, spot);
		context.waitTicks(8);
		look(aim.getCenter(), false);
		context.waitTicks(4);
	}

	/** A cell from which a click reaches the middle of a box with nothing in the way, as near to two blocks from its side as there is. */
	private static @Nullable Vec3 sight(ServerLevel level, AABB aim) {
		Vec3 middle = aim.getCenter();
		BlockPos foot = BlockPos.containing(aim.getBottomCenter());
		Vec3 best = null;
		double bestOff = Double.MAX_VALUE;
		for (BlockPos feet : BlockPos.betweenClosed(foot.offset(-6, -3, -6), foot.offset(6, 2, 6))) {
			if (!free(level, feet)) {
				continue;
			}
			Vec3 at = Vec3.atBottomCenterOf(feet);
			Vec3 eye = at.add(0, EYE, 0);
			Vec3 side = aim.clip(eye, middle).orElse(null);
			double away = side == null ? 0 : eye.distanceTo(side);
			double off = Math.abs(away - 2);
			// Three blocks is as far as a hand reaches.
			if (away < 0.8 || away > 2.7 || off >= bestOff) {
				continue;
			}
			BlockHitResult hit = level.clip(new ClipContext(eye, middle, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, CollisionContext.empty()));
			if (hit.getType() == HitResult.Type.MISS || eye.distanceTo(hit.getLocation()) > away - 0.05) {
				best = at;
				bestOff = off;
			}
		}
		return best;
	}

	// the client

	/** The nearest thing to a spot that takes a click, as the client knows it, or null when it knows none that near and that wide. */
	private @Nullable AABB box(Vec3 spot, double within, float width) {
		return context.computeOnClient(client -> {
			AABB best = null;
			double bestAway = within;
			for (Entity each : client.level.entitiesForRendering()) {
				double away = each.position().distanceTo(spot);
				if (each != client.player && each.isPickable() && each.getBbWidth() >= width && away <= bestAway) {
					best = each.getBoundingBox();
					bestAway = away;
				}
			}
			return best;
		});
	}

	/** How many click boxes stand at each spot the walk uses, as the client sees it from there. */
	private int[] boxes() {
		int[] count = new int[SPOTS.length];
		for (int i = 0; i < SPOTS.length; i++) {
			Vec3 spot = mark(SPOTS[i]);
			Vec3 beside = on(player -> stand(player.level(), spot, 2, 6, false));
			put(beside == null ? spot : beside, spot);
			context.waitTicks(30);
			count[i] = context.computeOnClient(client -> {
				int found = 0;
				for (Entity each : client.level.entitiesForRendering()) {
					found += each.getType() == EntityTypes.INTERACTION && each.position().distanceTo(spot) < 14 ? 1 : 0;
				}
				return found;
			});
		}
		return count;
	}

	/** Turns to a point. {@code level} keeps the eyes on the way for somebody who walks. */
	private void look(Vec3 to, boolean level) {
		float[] way = context.computeOnClient(client -> {
			Vec3 off = to.subtract(client.player.getEyePosition());
			float yaw = (float) Math.toDegrees(Math.atan2(-off.x, off.z));
			return new float[] {yaw, level ? 10 : (float) -Math.toDegrees(Math.atan2(off.y, Math.hypot(off.x, off.z)))};
		});
		context.getInput().lookAt(way[0], way[1]);
	}

	private void press(int button) {
		context.getInput().pressMouse(button);
	}

	/** Takes the first hotbar stack of that name in hand. False when there is none. */
	private boolean hold(String name) {
		int slot = context.computeOnClient(client -> {
			for (int i = 0; i < 9; i++) {
				if (client.player.getInventory().getItem(i).getHoverName().getString().startsWith(name)) {
					return i;
				}
			}
			return -1;
		});
		if (slot < 0) {
			return false;
		}
		if (context.computeOnClient(client -> client.player.getInventory().getSelectedSlot()) != slot) {
			context.getInput().pressKey(options -> options.keyHotbarSlots[slot]);
			context.waitTicks(3);
		}
		return true;
	}

	private int emptySlot() {
		return context.computeOnClient(client -> {
			for (int i = 0; i < 8; i++) {
				if (client.player.getInventory().getItem(i).isEmpty()) {
					return i;
				}
			}
			return 7;
		});
	}

	/** The first slot of the open screen whose thing has a name that starts with this, or -1. */
	private int slot(String name) {
		String wanted = name.toLowerCase(Locale.ROOT);
		return context.computeOnClient(client -> {
			if (client.gui.screen() instanceof AbstractContainerScreen<?> screen) {
				List<Slot> slots = screen.getMenu().slots;
				for (int i = 0; i < slots.size(); i++) {
					if (!slots.get(i).getItem().isEmpty() && slots.get(i).getItem().getHoverName().getString().toLowerCase(Locale.ROOT).startsWith(wanted)) {
						return i;
					}
				}
			}
			return -1;
		});
	}

	/** The lot the practice coins are enough for. */
	private int affordable() {
		return context.computeOnClient(client -> {
			List<Slot> slots = client.player.containerMenu.slots;
			for (int i = 0; i < slots.size(); i++) {
				ItemLore lore = slots.get(i).getItem().get(DataComponents.LORE);
				for (Component each : lore == null ? List.<Component>of() : lore.lines()) {
					Matcher price = PRICE.matcher(each.getString());
					if (price.find() && Long.parseLong(price.group(1).replaceAll("\\D", "")) <= 500) {
						return i;
					}
				}
			}
			return -1;
		});
	}

	/** Moves the mouse over that thing in the open screen and clicks it. False when no such thing is there. */
	private boolean click(@Nullable String name) {
		return name != null && clickSlot(slot(name));
	}

	private boolean clickSlot(int slot) {
		if (slot < 0) {
			return false;
		}
		int[] at = context.computeOnClient(client -> {
			if (!(client.gui.screen() instanceof AbstractContainerScreen<?> screen)) {
				return null;
			}
			Slot each = screen.getMenu().slots.get(slot);
			int scale = client.getWindow().getGuiScale();
			return new int[] {(corner(screen, "leftPos") + each.x + 8) * scale, (corner(screen, "topPos") + each.y + 8) * scale};
		});
		if (at == null) {
			return false;
		}
		context.getInput().setCursorPos(at[0], at[1]);
		context.waitTicks(3);
		press(LEFT);
		context.waitTicks(10);
		return true;
	}

	private static int corner(AbstractContainerScreen<?> screen, String name) {
		try {
			java.lang.reflect.Field field = AbstractContainerScreen.class.getDeclaredField(name);
			field.setAccessible(true);
			return field.getInt(screen);
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	private void closeScreen() {
		for (int press = 0; press < 3 && title() != null; press++) {
			context.getInput().pressKey(InputConstants.KEY_ESCAPE);
			context.waitTicks(6);
		}
	}

	/** The title of the open screen, or null with none open. */
	private @Nullable String title() {
		return context.computeOnClient(client -> client.gui.screen() == null ? null : client.gui.screen().getTitle().getString());
	}

	/** The line over the hotbar. */
	private String overlay() {
		return context.computeOnClient(client -> {
			try {
				java.lang.reflect.Field field = client.gui.hud.getClass().getDeclaredField("overlayMessageString");
				field.setAccessible(true);
				Object shown = field.get(client.gui.hud);
				return shown == null ? "" : ((Component) shown).getString();
			} catch (ReflectiveOperationException e) {
				throw new IllegalStateException(e);
			}
		});
	}

	/** The purse without what the City Pass paid for the houses the walk leads into. */
	private static long earned(ServerPlayer player) {
		return Coins.purse(player.getUUID()) - 100L * CityPass.count(player);
	}

	private int bossBars() {
		return context.computeOnClient(client -> {
			try {
				java.lang.reflect.Field field = client.gui.hud.getBossOverlay().getClass().getDeclaredField("events");
				field.setAccessible(true);
				return ((java.util.Map<?, ?>) field.get(client.gui.hud.getBossOverlay())).size();
			} catch (ReflectiveOperationException e) {
				throw new IllegalStateException(e);
			}
		});
	}

	private String crosshair() {
		return context.computeOnClient(client -> client.hitResult instanceof EntityHitResult entity ? entity.getEntity().getType().toString()
			: client.hitResult instanceof BlockHitResult block && block.getType() != HitResult.Type.MISS ? client.level.getBlockState(block.getBlockPos()) + " at " + block.getBlockPos().toShortString()
			: "nothing");
	}

	private void command(String text) {
		context.runOnClient(client -> client.player.connection.sendCommand(text));
		context.waitTicks(4);
	}

	/** What the walk has said since the chat was last read, or nothing. */
	private String told() {
		String said = String.join(" // ", unread().stream().filter(each -> each.startsWith(PREFIX)).map(each -> each.substring(PREFIX.length()).strip()).toList());
		if (!said.isEmpty()) {
			line = said;
		}
		return said;
	}

	/** Everything in chat since it was last read. */
	private String chatted() {
		return String.join(" // ", unread());
	}

	private List<String> unread() {
		context.waitTick();
		synchronized (chat) {
			List<String> since = chat.subList(heard, chat.size()).stream().map(each -> each.replace('\n', ' ')).toList();
			heard = chat.size();
			return since;
		}
	}

	// the rest

	private <T> T on(Function<ServerPlayer, T> ask) {
		return server.computeOnServer(s -> ask.apply(s.getPlayerList().getPlayers().getFirst()));
	}

	private String step() {
		return on(TutorialPeek::step);
	}

	private long now() {
		return on(player -> Tasks.tick());
	}

	/** Waits for the step to be over. False when it is not in that time. */
	private boolean left(String step, int ticks) {
		for (int waited = 0; waited < ticks; waited += 2) {
			if (!step().equals(step)) {
				return true;
			}
			context.waitTicks(2);
		}
		return !step().equals(step);
	}

	private void picture(int number, String step, String which) {
		context.takeScreenshot(String.format(Locale.ROOT, "%s-%02d-%s-%s", pictures, number, step, which));
	}

	private void expect(boolean fine, String what) {
		if (fine) {
			System.out.println("[tutorial] fine: " + what);
		} else {
			problem(what);
		}
	}

	private void problem(String what) {
		problems.add(pictures + ": " + what);
		System.out.println("[tutorial] PROBLEM " + what);
	}
}
