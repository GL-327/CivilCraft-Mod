package com.civilcraft.world.copies;

import com.civilcraft.economy.Coins;
import com.civilcraft.items.CustomItems;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.test.TestClient;
import com.civilcraft.world.labs.Doors;
import com.civilcraft.world.labs.LabDials;
import java.util.List;
import java.util.function.Function;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Plays the copies through once, the way a player would meet them: goes in through a wrecked lab, beats what holds the way down,
 * mends that and goes on, dies and fetches the pack, is found, and takes the Way Out. Run with {@code -Ptests=copyplay}.
 */
public class CopiesPlayTest implements FabricClientGameTest {
	private ClientGameTestContext context;
	private TestServerContext server;
	private TestSingleplayerContext world;

	@Override
	public void runTest(ClientGameTestContext given) {
		if (!TestClient.selected("copyplay")) return;
		context = given;
		TestClient.quiet(context);
		try (TestSingleplayerContext made = context.worldBuilder().setUseConsistentSettings(false).adjustSettings(settings -> settings.setSeed("civilcraft-bot")).create()) {
			world = made;
			server = made.getServer();
			TestClient.rest(context);
			for (String line : new String[] {"gamerule advance_time false", "gamerule immediate_respawn true", "gamerule keep_inventory false", "time set noon", "gamemode survival @a",
				"effect give @a minecraft:resistance infinite 4 true"}) {
				server.runCommand(line);
			}
			Copy first = Copies.byLabel("A1"), second = Copies.next(first);
			goInThroughALab(first);
			beatTheBoss(first, second);
			goOnDown(first, second);
			dieAndComeBack(first);
			beFound(first);
			takeTheWayOut();
		}
	}

	private <T> T on(Function<ServerPlayer, T> ask) {
		return server.computeOnServer(s -> ask.apply(s.getPlayerList().getPlayers().getFirst()));
	}

	private void check(boolean fine, String what) {
		System.out.println("[copyplay] " + (fine ? "ok   " : "FAIL ") + what);
		if (!fine) {
			context.takeScreenshot("copyplay-failed");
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

	private static void give(ServerPlayer player, String id, int count) {
		player.getInventory().add(CustomItems.resolve(id, count));
	}

	/** The way in for everybody: a wrecked lab whose ring is put back together and turned to the first copy from its desk. */
	private void goInThroughALab(Copy first) {
		check(!on(player -> Trips.go(player, Copies.next(first), true)), "the second copy is closed at the start");
		check(!on(player -> CopyLog.isOpen(player, first)), "the first copy waits on its research");
		String lab = LabDials.reachAny(context, server);
		check(true, "a wrecked lab stands where the world has one");
		context.waitTicks(100);
		on(player -> {
			LabDials.stand(player, LabDials.door(lab), 9);
			return null;
		});
		context.waitTicks(40);
		TestClient.rest(context);
		context.takeScreenshot("copyplay-lab-wreck");
		check(on(player -> LabDials.dial(player, LabDials.door(lab), first)) != null, "a ring in pieces dials nothing");
		check(on(player -> Doors.mend(player.level(), LabDials.door(lab))), "the parts go in and it starts up");
		waitFor(600, "the ring runs", player -> Doors.runs(player.level(), LabDials.door(lab)));
		check(on(player -> LabDials.dial(player, LabDials.door(lab), first)) != null, "the desk will not dial a copy that is not open yet");
		server.runCommand("cca research unlock @a[limit=1] " + Gates.KNOWS_HOW);
		check(on(player -> CopyLog.isOpen(player, first)), "Ring Repair opens the top of every line");
		on(player -> {
			LabDials.sit(player, LabDials.door(lab));
			return null;
		});
		context.waitTicks(10);
		context.takeScreenshot("copyplay-lab-desk");
		on(player -> {
			player.closeContainer();
			return null;
		});
		check(on(player -> LabDials.dial(player, LabDials.door(lab), first)) == null, "then it does");
		context.waitTicks(60);
		context.takeScreenshot("copyplay-lab-open");
		on(player -> {
			LabDials.stand(player, LabDials.door(lab), 3);
			return null;
		});
		context.waitTicks(10);
		context.getInput().holdKeyFor(options -> options.keyUp, 40);
		waitFor(300, "walking through the ring leads to copy " + first.label, player -> Copies.of(player.level()) == first && player.onGround());
		TestClient.rest(context);
	}

	/** Walks into the boss's place, waits for it to get up and then takes it down in a few blows. */
	private void fight(Copy copy) {
		BlockPos lair = on(player -> CopyWorlds.sites(copy).bossPlace().zone("boss"));
		server.runCommand("execute in civilcraft:" + copy.path() + " run tp @a " + (lair.getX() + 6) + " " + (lair.getY() + 1) + " " + lair.getZ());
		waitFor(400, "the boss of copy " + copy.label + " wakes", player -> BossPlaces.fight(copy) != null);
		context.waitTicks(160);
		for (int blow = 0; blow < 60 && on(player -> BossPlaces.fight(copy) != null); blow++) {
			on(player -> {
				BossFight boss = BossPlaces.fight(copy);
				if (boss != null && boss.boss().isAlive()) {
					Damage.deal(boss.boss(), player, Hit.trueDamage(com.civilcraft.stats.Vitals.maxHp(boss.boss()) * 0.12).ignoringIFrames());
				}
				return null;
			});
			context.waitTicks(10);
		}
		check(on(player -> BossPlaces.fight(copy) == null), "the boss of copy " + copy.label + " can be beaten");
	}

	private void beatTheBoss(Copy first, Copy second) {
		fight(first);
		context.waitTicks(40);
		context.takeScreenshot("copyplay-boss-down");
		check(on(player -> CopyLog.hasBeaten(player, first)), "the win is written down");
		check(!on(player -> CopyLog.isOpen(player, second)), "beating the keeper alone opens nothing below");
		on(player -> {
			Finds.heldThinPoint(first, java.util.List.of(player));
			return null;
		});
		check(on(player -> CopyLog.foundThinPoint(player, first)), "a held thin point goes on the file");
		check(on(player -> CopyAccess.needs(player, second).stream().anyMatch(need -> need.text().contains("thin point") && need.met())), "the desk sees the thin point");
		on(player -> CopyLog.open(player, second));
		check(!on(player -> BossPlaces.ready(first)), "the boss rests after it has fallen");
		waitFor(100, "it leaves its part behind", player -> Cost.count(player, first.part()) > 0
			|| !player.level().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, player.getBoundingBox().inflate(40), item -> first.part().equals(CustomItems.idOf(item.getItem()))).isEmpty());
	}

	private void goOnDown(Copy first, Copy second) {
		Gates.Gate down = new Gates.Gate(Gates.Kind.DOWN, first, null);
		BlockPos hole = on(player -> CopyWorlds.sites(first).bossPlace().zone("tunnel"));
		on(player -> {
			Gates.repair(down, player, hole);
			return null;
		});
		check(!on(player -> down.repaired()), "an empty pack mends nothing");
		on(player -> {
			give(player, first.ores().get(0).pureId(), 8);
			give(player, first.ores().get(1).pureId(), 6);
			give(player, first.ores().get(2).pureId(), 4);
			Gates.repair(down, player, hole);
			return null;
		});
		check(on(player -> down.repaired()), "the way down is mended with the copy's own ore");
		check(on(player -> Trips.go(player, second, true)), "it goes on down");
		waitFor(300, "the player stands in copy " + second.label, player -> Copies.of(player.level()) == second && player.onGround());
		on(player -> {
			Trips.home(player);
			return null;
		});
		waitFor(100, "home is the server world", player -> Copies.of(player.level()) == null);
		on(player -> {
			// The research halves the parts, so some of the ore is left over.
			player.getInventory().clearContent();
			return null;
		});
		check(on(player -> Trips.ticket(player, first) == null), "there is no way straight back without ore");
		on(player -> {
			give(player, first.ores().get(0).rawId(), 1);
			return null;
		});
		check(on(player -> first.ores().get(0).rawId().equals(Trips.ticket(player, first))), "one piece of ore is the way straight back");
	}

	private void dieAndComeBack(Copy first) {
		on(player -> {
			player.getInventory().clearContent();
			player.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.IRON_CHESTPLATE));
			player.getInventory().add(new ItemStack(Items.DIAMOND, 7));
			Trips.enter(player, first);
			return null;
		});
		context.waitTicks(60);
		server.runCommand("effect clear @a");
		server.runCommand("kill @a");
		waitFor(400, "whoever dies in a copy wakes at its way in", player -> player.isAlive() && Copies.of(player.level()) == first
			&& player.getItemBySlot(EquipmentSlot.CHEST).isEmpty() && Cost.count(player, "minecraft:diamond") == 0);
		context.waitTicks(60);
		context.takeScreenshot("copyplay-question");
		server.runCommand("execute as @a run death letgo");
		server.runCommand("effect give @a minecraft:resistance infinite 4 true");
		context.waitTicks(60);
		check(on(player -> FallenPacks.of(player).size() == 1), "the pack lies in the copy");
		var pack = on(player -> FallenPacks.of(player).getFirst());
		server.runCommand("execute in civilcraft:" + first.path() + " run tp @a " + pack.x + " " + pack.y + " " + (pack.z - 3) + " 0 10");
		context.waitTicks(50);
		context.takeScreenshot("copyplay-pack");
		on(player -> {
			FallenPacks.openAll(player);
			return null;
		});
		check(on(player -> Cost.count(player, "minecraft:diamond") == 7 && Cost.count(player, "minecraft:iron_chestplate") == 1
			&& FallenPacks.of(player).isEmpty()), "picking it up gives everything back");
	}

	private void beFound(Copy first) {
		check(on(player -> Notice.word(player)).contains("Unseen"), "nobody is noticed at first");
		// Out from beside the tunnel, where nothing looks.
		server.runCommand("execute as @a at @s run cca copy site");
		context.waitTicks(40);
		on(player -> {
			Notice.set(player, 72);
			return null;
		});
		waitFor(200, "being hunted brings the hunter", player -> {
			for (net.minecraft.world.entity.Entity each : player.level().getAllEntities()) {
				if (each.entityTags().contains(Packs.HUNTER_TAG)) {
					return true;
				}
			}
			return false;
		});
		context.takeScreenshot("copyplay-hunted");
		on(player -> {
			Notice.forget(player);
			Trips.home(player);
			return null;
		});
		context.waitTicks(20);
	}

	private void takeTheWayOut() {
		long before = on(player -> Coins.purse(player.getUUID()));
		on(player -> {
			Runs.start(List.of(player));
			return null;
		});
		waitFor(200, "the Way Out starts in a copy", player -> Runs.on(player) && Copies.of(player.level()) != null);
		int steps = on(player -> Runs.of(player.getUUID()).steps.size());
		check(steps >= 2, "it has a step for the copies that are open, and it has " + steps);
		for (int step = 0; step < steps; step++) {
			Copy copy = on(player -> Runs.of(player.getUUID()).copy());
			fight(copy);
			context.waitTicks(60);
			if (step < steps - 1) {
				check(on(player -> Runs.of(player.getUUID()).cleared && Runs.of(player.getUUID()).coins > 0), "the case fills after the first fight");
				context.takeScreenshot("copyplay-case");
				on(player -> {
					player.closeContainer();
					Runs.next(Runs.of(player.getUUID()));
					return null;
				});
				context.waitTicks(40);
			}
		}
		waitFor(300, "it comes out where it went in", player -> !Runs.on(player) && Copies.of(player.level()) == null);
		check(on(player -> Coins.purse(player.getUUID())) > before, "the case is paid out");
	}
}
