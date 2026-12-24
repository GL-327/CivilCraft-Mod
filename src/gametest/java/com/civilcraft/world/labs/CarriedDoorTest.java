package com.civilcraft.world.labs;

import com.civilcraft.items.CustomItems;
import com.civilcraft.test.TestClient;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.Gates;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.Set;
import java.util.function.Function;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Carries a desk to a floor of somebody's own and builds a doorway from nothing in front of it: every part is put in by hand, the desk
 * starts it, dials a copy and is walked into, and at the end the desk is unbolted and the ring goes dark. Run with
 * {@code -Ptests=carried}.
 */
public final class CarriedDoorTest implements FabricClientGameTest {
	private static final int X = 700, Y = 150, Z = 700, HALF = 20;

	private ClientGameTestContext context;
	private TestServerContext server;

	@Override
	public void runTest(ClientGameTestContext given) {
		if (!TestClient.selected("carried")) return;
		context = given;
		TestClient.quiet(context);
		try (TestSingleplayerContext world = context.worldBuilder().setUseConsistentSettings(false).adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			server = world.getServer();
			for (String line : new String[] {"gamerule advance_time false", "gamerule spawn_mobs false", "gamerule send_command_feedback false", "time set noon", "gamemode creative @a",
				"tp @a " + X + " " + (Y + 10) + " " + Z}) {
				server.runCommand(line);
			}
			context.waitTicks(40);
			TestClient.rest(context);
			box(Y, Y, "smooth_stone");
			box(Y + 1, Y + 10, "air");
			box(Y + 11, Y + 20, "air");
			on(player -> {
				player.getInventory().clearContent();
				stand(player, new Vec3(X + 0.5, Y + 1, Z + 12.5), 180, 40);
				player.setItemInHand(InteractionHand.MAIN_HAND, CustomItems.stack(Parts.DESK, 1));
				return null;
			});
			server.runCommand("gamemode survival @a");
			context.waitTicks(20);
			use();
			check(on(player -> made() != null), "the desk is bolted down and plans a ring in front of it");
			check(on(player -> player.getMainHandItem().isEmpty()), "the desk has left the hand");
			view(18, 7);
			context.takeScreenshot("carried-1-outline");
			coolant();
			build();
			view(18, 7);
			context.takeScreenshot("carried-3-built");
			start();
			dial();
			walk();
			leave();
		}
	}

	/** Lays the whole coolant line from the desk's screen, out of the pack. */
	private void coolant() {
		openDesk();
		int wanted = on(player -> {
			int left = Parts.wanted(Parts.Step.COOLANT, Doors.progress(player.level(), made()));
			player.getInventory().setItem(9, CustomItems.stack(Parts.COOLANT, left));
			return left;
		});
		for (int left = wanted - 1; left >= 0; left--) {
			int then = left;
			click(Parts.Step.COOLANT.text);
			context.waitTicks(6);
			check(on(player -> Parts.wanted(Parts.Step.COOLANT, Doors.progress(player.level(), made())) == then), "a length of coolant goes in from the desk, " + then + " to go");
		}
		check(on(player -> player.getInventory().getItem(9).isEmpty()), "the pack has none of it left");
		context.takeScreenshot("carried-2-desk-parts");
		on(player -> {
			player.closeContainer();
			return null;
		});
	}

	/** Puts the other parts in the way somebody does: beside the spot, part in hand, one press for each. A press that meets the desk does as well. */
	private void build() {
		int pressed = 0;
		for (int guard = 0; guard < 120; guard++) {
			String part = on(player -> {
				Parts.Step next = Parts.open(Doors.progress(player.level(), made())).stream().filter(step -> step != Parts.Step.START).findFirst().orElse(null);
				if (next == null) {
					return null;
				}
				BlockPos target = Fitting.target(made(), next, player.position());
				Vec3 beside = Vec3.atBottomCenterOf(new BlockPos(target.getX(), Y + 1, target.getZ())).add(made().axis().scale(3));
				Vec3 way = Vec3.atCenterOf(target).subtract(beside.add(0, 1.62, 0));
				stand(player, beside, (float) Math.toDegrees(Math.atan2(-way.x, way.z)), (float) -Math.toDegrees(Math.atan2(way.y, way.horizontalDistance())));
				player.setItemInHand(InteractionHand.MAIN_HAND, CustomItems.stack(next.part, 1));
				return next.part;
			});
			if (part == null) {
				check(pressed > 10, "every part is in after " + pressed + " presses");
				return;
			}
			context.waitTicks(6);
			use();
			check(on(player -> player.getMainHandItem().isEmpty()), "a " + part + " goes in, press " + ++pressed);
		}
		check(false, "the ring is never whole");
	}

	private void start() {
		openDesk();
		context.takeScreenshot("carried-3-desk-ready");
		click("Start it up");
		context.waitTicks(20);
		on(player -> {
			player.closeContainer();
			return null;
		});
		view(18, 7);
		context.waitTicks(30);
		context.takeScreenshot("carried-4-starting");
		waitFor(800, "the ring runs", player -> Doors.runs(player.level(), made()));
	}

	private void dial() {
		Copy first = Copies.byLabel("A1");
		server.runCommand("cca research unlock @a[limit=1] " + Gates.KNOWS_HOW);
		openDesk();
		context.takeScreenshot("carried-5-list");
		click(first.name);
		context.waitTicks(60);
		check(on(player -> first.label.equals(made().dialled)), "the desk dials " + first.label);
		view(14, 3);
		context.waitTicks(20);
		TestClient.rest(context);
		context.takeScreenshot("carried-6-open");
	}

	private void walk() {
		on(player -> {
			LabDials.stand(player, made(), 3);
			return null;
		});
		context.waitTicks(10);
		context.getInput().holdKeyFor(options -> options.keyUp, 40);
		waitFor(300, "walking into it leads to A1", player -> Copies.of(player.level()) == Copies.byLabel("A1") && player.onGround());
		TestClient.rest(context);
		context.takeScreenshot("carried-7-there");
		context.getInput().holdKeyFor(options -> options.keyDown, 60);
		waitFor(300, "a few steps back lead home again", player -> Copies.of(player.level()) == null);
		context.waitTicks(20);
		double off = on(player -> made().film().distanceTo(player.position()));
		check(off < 14, String.format("and home is the ring they went in by, %.1f blocks off", off));
		context.takeScreenshot("carried-8-home");
	}

	/** Takes the desk along again. */
	private void leave() {
		openDesk();
		click("Unbolt the desk");
		context.waitTicks(10);
		click("Click again to unbolt");
		context.waitTicks(20);
		check(on(player -> player.getInventory().hasAnyMatching(stack -> Parts.DESK.equals(CustomItems.idOf(stack)))), "the desk is back in the pack");
		check(on(player -> !Doors.runs(player.level(), made())), "the ring is dark without it");
		view(18, 7);
		context.waitTicks(20);
		context.takeScreenshot("carried-9-dark");
	}

	private void openDesk() {
		on(player -> {
			player.closeContainer();
			BlockPos desk = made().desk();
			Vec3 at = Vec3.atBottomCenterOf(desk).add(Vec3.atLowerCornerOf(made().deskFacing().getUnitVec3i()).scale(-2));
			Vec3 way = Vec3.atCenterOf(desk).subtract(at.add(0, 1.62, 0));
			stand(player, at, (float) Math.toDegrees(Math.atan2(-way.x, way.z)), (float) -Math.toDegrees(Math.atan2(way.y, way.horizontalDistance())));
			player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
			return null;
		});
		context.waitTicks(20);
		use();
		context.waitTicks(10);
		check(on(player -> player.containerMenu != player.inventoryMenu), "the desk opens");
	}

	/** Presses the button whose name holds {@code text}. */
	private void click(String text) {
		int slot = context.computeOnClient(client -> client.player.containerMenu.slots.stream()
			.filter(each -> each.hasItem() && each.getItem().getHoverName().getString().contains(text)).mapToInt(each -> each.index).findFirst().orElse(-1));
		check(slot >= 0, "the desk shows \"" + text + "\"");
		context.runOnClient(client -> client.gameMode.handleContainerInput(client.player.containerMenu.containerId, slot, 0, ContainerInput.PICKUP, client.player));
	}

	private void use() {
		context.getInput().pressMouse(InputConstants.MOUSE_BUTTON_RIGHT);
		context.waitTicks(6);
	}

	private void view(double away, double up) {
		server.runCommand("gamemode spectator @a");
		on(player -> {
			LabDials.look(player, made(), away, up);
			return null;
		});
		context.waitTicks(20);
		server.runCommand("gamemode survival @a");
	}

	private void box(int from, int to, String block) {
		server.runCommand("fill " + (X - HALF) + " " + from + " " + (Z - HALF) + " " + (X + HALF) + " " + to + " " + (Z + HALF) + " " + block);
	}

	private static Door made() {
		return Doors.all().stream().filter(door -> door.fromNothing).findFirst().orElse(null);
	}

	private static void stand(ServerPlayer player, Vec3 at, float yaw, float pitch) {
		player.teleportTo(player.level().getServer().overworld(), at.x, at.y, at.z, Set.of(), yaw, pitch, true);
	}

	private <T> T on(Function<ServerPlayer, T> ask) {
		return server.computeOnServer(s -> ask.apply(s.getPlayerList().getPlayers().getFirst()));
	}

	private void check(boolean fine, String what) {
		System.out.println("[carried] " + (fine ? "ok   " : "FAIL ") + what);
		if (!fine) {
			context.takeScreenshot("carried-failed");
			throw new AssertionError(what);
		}
	}

	private void waitFor(int ticks, String what, Function<ServerPlayer, Boolean> until) {
		for (int waited = 0; waited < ticks; waited += 5) {
			if (on(until)) {
				check(true, what);
				return;
			}
			context.waitTicks(5);
		}
		check(false, what + " (waited " + ticks + " ticks)");
	}
}
