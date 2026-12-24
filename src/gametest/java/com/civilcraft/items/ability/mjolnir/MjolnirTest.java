package com.civilcraft.items.ability.mjolnir;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.State;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Where;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.BiConsumer;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.phys.Vec3;

/**
 * Mjolnir without a client: who may use it, what each power does, and every way the one hammer of a world is kept single. A
 * stand-in for the client moves the player by the speed the server sent. Feel and the look of it need the client test.
 * Test players join in the End only.
 */
public class MjolnirTest {
	private static final int HIGH = 220;

	private static ServerLevel apart(GameTestHelper helper) {
		return helper.getLevel().getServer().getLevel(Level.END);
	}

	/** A podium state with nothing worthy and a new id, so no test depends on another. */
	private static State reset() {
		State state = Mjolnir.state();
		state.worthy.clear();
		state.backToPodium(UUID.randomUUID().toString(), System.currentTimeMillis());
		state.podiumDimension = "";
		return state;
	}

	/** A world has one hammer and one record of it, so these take turns: each starts when the one before has let go of it. */
	@GameTest(maxTicks = 1600)
	public void theOneHammerInEveryHand(GameTestHelper helper) {
		List<BiConsumer<GameTestHelper, Runnable>> turns = List.of(
			MjolnirTest::aWorthyBlowChainsLightningToTheNeighbours,
			MjolnirTest::anUnworthyHolderDoesNoDamageAndIsSlowed,
			MjolnirTest::creativeIsWorthyAndAnAdminFlagCanBeGivenAndTaken,
			MjolnirTest::aThrownHammerStrikesTheFirstThingAndComesBack,
			MjolnirTest::flightSteersWithTheEyesAndSpendsTheStormCharge,
			MjolnirTest::theRealHammerIsKeptAndCopiesAreTakenAway,
			MjolnirTest::aTestingCopyStaysWhileItsOwnerIsCreativeAndGoesWhenTheyAreNot,
			MjolnirTest::aChestWithACopyIsEmptiedOfIt,
			MjolnirTest::lavaAndTheVoidSendItBackToThePodiumUnderANewId,
			MjolnirTest::aHolderAwayLongerThanTheLimitLosesIt,
			MjolnirTest::onlyAWorthyPlayerLiftsItFromThePodium);
		next(helper, turns, 0);
	}

	private static void next(GameTestHelper helper, List<BiConsumer<GameTestHelper, Runnable>> turns, int turn) {
		if (turn == turns.size()) {
			System.out.println("[mjolnir] all " + turns.size() + " turns done");
			// Said from inside a step of its own. A test that ends anywhere else is never reported, and when it is the last of its group the next group never starts.
			helper.runAfterDelay(1, helper::succeed);
			return;
		}
		// Never from inside a step: the runner is walking its list of steps then, and adding to it crashes the server or runs a step twice.
		turns.get(turn).accept(helper, () -> Tasks.later(2, () -> next(helper, turns, turn + 1)));
	}

	private static void aWorthyBlowChainsLightningToTheNeighbours(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		Vec3 at = new Vec3(helper.absolutePos(BlockPos.ZERO).getX() + 0.5, HIGH, helper.absolutePos(BlockPos.ZERO).getZ() + 0.5);
		ServerPlayer player = holder(helper, "mj-worthy", at, Hammer.unique(state.id));
		state.heldBy(player.getStringUUID(), "mj-worthy", System.currentTimeMillis());
		state.setWorthy(player.getStringUUID(), true);
		Mob first = husk(level, at.add(2, 0, 0));
		Mob second = husk(level, at.add(4, 0, 0));
		Mob third = husk(level, at.add(4, 0, 3));
		helper.runAfterDelay(3, () -> {
			Damage.deal(first, player, Hit.melee(Damage.meleeBase(player)).ignoringIFrames().knockback(0));
			helper.assertTrue(!first.isAlive() || first.getHealth() < first.getMaxHealth(), "The target was not hurt");
			helper.assertTrue(!second.isAlive() || second.getHealth() < second.getMaxHealth(), "The lightning did not jump to the next enemy");
			helper.assertTrue(!third.isAlive() || third.getHealth() < third.getMaxHealth(), "The lightning did not jump on to the third");
			first.discard();
			second.discard();
			third.discard();
			leave(player);
			done.run();
		});
	}

	private static void anUnworthyHolderDoesNoDamageAndIsSlowed(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		Vec3 at = new Vec3(helper.absolutePos(BlockPos.ZERO).getX() + 0.5, HIGH, helper.absolutePos(BlockPos.ZERO).getZ() + 40.5);
		ServerPlayer player = holder(helper, "mj-unworthy", at, Hammer.unique(state.id));
		state.heldBy(player.getStringUUID(), "mj-unworthy", System.currentTimeMillis());
		Mob target = husk(level, at.add(2, 0, 0));
		helper.runAfterDelay(6, () -> {
			float before = target.getHealth();
			Damage.deal(target, player, Hit.melee(Damage.meleeBase(player)).ignoringIFrames().knockback(0));
			helper.assertTrue(target.isAlive() && target.getHealth() >= before, "An unworthy swing hurt something");
			helper.assertTrue(player.hasEffect(MobEffects.SLOWNESS), "An unworthy holder was not slowed");
			helper.assertTrue(!Abilities.fire(player, Trigger.RIGHT_CLICK, AbilityContext.NONE), "An unworthy press did something");
			helper.assertTrue(!Powers.flying(player) && !Powers.out(player), "An unworthy press took off or threw");
			target.discard();
			leave(player);
			done.run();
		});
	}

	private static void creativeIsWorthyAndAnAdminFlagCanBeGivenAndTaken(GameTestHelper helper, Runnable done) {
		State state = reset();
		Vec3 at = new Vec3(helper.absolutePos(BlockPos.ZERO).getX() + 0.5, HIGH, helper.absolutePos(BlockPos.ZERO).getZ() + 80.5);
		ServerPlayer player = holder(helper, "mj-creative", at, Hammer.testing("x"));
		helper.runAfterDelay(2, () -> {
			helper.assertTrue(!Mjolnir.worthy(player), "A survival player with no flag was worthy");
			player.setGameMode(GameType.CREATIVE);
			helper.assertTrue(Mjolnir.worthy(player), "Creative was not worthy");
			player.setGameMode(GameType.SURVIVAL);
			state.setWorthy(player.getStringUUID(), true);
			helper.assertTrue(Mjolnir.worthy(player), "The flag did not make a player worthy");
			state.setWorthy(player.getStringUUID(), false);
			helper.assertTrue(!Mjolnir.worthy(player), "Taking the flag away did nothing");
			leave(player);
			done.run();
		});
	}

	private static void aThrownHammerStrikesTheFirstThingAndComesBack(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		Vec3 at = new Vec3(helper.absolutePos(BlockPos.ZERO).getX() + 0.5, HIGH, helper.absolutePos(BlockPos.ZERO).getZ() + 120.5);
		ServerPlayer player = holder(helper, "mj-throw", at, Hammer.unique(state.id));
		state.heldBy(player.getStringUUID(), "mj-throw", System.currentTimeMillis());
		state.setWorthy(player.getStringUUID(), true);
		player.teleportTo(level, at.x, at.y, at.z, Set.of(), -90, 0, true);
		// Turned to -90 the thrower looks east.
		Mob target = husk(level, at.add(9, 0, 0));
		helper.runAfterDelay(3, () -> helper.assertTrue(Abilities.fire(player, Trigger.RIGHT_CLICK, AbilityContext.NONE), "The press was refused"));
		// The button comes up after three ticks: a tap.
		helper.runAfterDelay(6, player::stopUsingItem);
		helper.runAfterDelay(12, () -> helper.assertTrue(Powers.out(player), "A tap did not throw it"));
		helper.runAfterDelay(50, () -> {
			helper.assertTrue(!target.isAlive() || target.getHealth() < target.getMaxHealth(), "The throw did not strike what it met");
			target.discard();
		});
		helper.runAfterDelay(140, () -> {
			helper.assertTrue(!Powers.out(player), "It did not come back by itself");
			helper.assertTrue(Hammer.holds(player.getMainHandItem(), state.id), "The hammer left the hand for good");
			leave(player);
			done.run();
		});
	}

	private static void flightSteersWithTheEyesAndSpendsTheStormCharge(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		BlockPos home = helper.absolutePos(BlockPos.ZERO).offset(0, 0, 160);
		force(level, home, true);
		Vec3 at = new Vec3(home.getX() + 0.5, HIGH, home.getZ() + 0.5);
		ServerPlayer player = holder(helper, "mj-fly", at, Hammer.unique(state.id));
		state.heldBy(player.getStringUUID(), "mj-fly", System.currentTimeMillis());
		state.setWorthy(player.getStringUUID(), true);
		player.teleportTo(level, at.x, at.y, at.z, Set.of(), 0, 0, true);
		double[] charge = new double[1];
		helper.runAfterDelay(3, () -> {
			charge[0] = Powers.charge(player);
			helper.assertTrue(Abilities.fire(player, Trigger.RIGHT_CLICK, AbilityContext.NONE), "The press was refused: worthy " + Mjolnir.worthy(player) + ", in hand " + player.getMainHandItem() + ", id fits " + Hammer.holds(player.getMainHandItem(), state.id) + ", riding " + player.isPassenger() + ", locked " + com.civilcraft.drius.Drius.locked(player) + ", " + Powers.state(player));
		});
		for (int t = 4; t < 60; t++) {
			int tick = t;
			helper.runAfterDelay(t, () -> {
				if (tick == 30) {
					player.setYRot(90);
				}
				if (tick == 34) {
					Vec3 turning = Powers.heading(player);
					helper.assertTrue(turning.x < -0.01 && turning.z > 0.1, "Just after a look west it should be part of the way round, not snapped there: " + turning);
				}
				if (Powers.flying(player)) {
					player.setPos(player.position().add(player.getDeltaMovement()));
				}
				if (Abilities.holding(player)) {
					Abilities.fire(player, Trigger.RIGHT_CLICK, AbilityContext.NONE);
				}
			});
		}
		helper.runAfterDelay(61, () -> {
			helper.assertTrue(Powers.flying(player), "It did not take off");
			Vec3 heading = Powers.heading(player);
			helper.assertTrue(heading.x < -0.9, "The heading did not come round to the eyes: " + heading);
			helper.assertTrue(Powers.charge(player) < charge[0] - 5, "The flight cost nothing");
			double speed = player.getDeltaMovement().length() * 20;
			helper.assertTrue(speed <= 31, "It outran the cap: " + speed + " blocks a second");
			player.stopUsingItem();
		});
		helper.runAfterDelay(66, () -> {
			helper.assertTrue(!Powers.flying(player), "It went on after the button came up");
			leave(player);
			force(level, home, false);
			done.run();
		});
	}

	private static void theRealHammerIsKeptAndCopiesAreTakenAway(GameTestHelper helper, Runnable done) {
		State state = reset();
		Vec3 at = new Vec3(helper.absolutePos(BlockPos.ZERO).getX() + 0.5, HIGH, helper.absolutePos(BlockPos.ZERO).getZ() + 200.5);
		ServerPlayer alice = holder(helper, "mj-alice", at, Hammer.unique(state.id));
		ServerPlayer bob = holder(helper, "mj-bob", at.add(3, 0, 0), Hammer.unique(state.id));
		ServerPlayer carol = holder(helper, "mj-carol", at.add(6, 0, 0), CustomItems.stack(Hammer.ID, 1));
		state.heldBy(alice.getStringUUID(), "mj-alice", System.currentTimeMillis());
		// A shulker box with one inside, and a second stack of the real id in the same pack.
		ItemStack box = new ItemStack(Items.SHULKER_BOX);
		box.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(List.of(Hammer.unique(state.id))));
		bob.getInventory().add(box);
		helper.runAfterDelay(3, () -> {
			Mjolnir.sweep();
			helper.assertTrue(Hammer.holds(alice.getMainHandItem(), state.id), "The real hammer was taken from its holder");
			helper.assertTrue(!Hammer.is(bob.getMainHandItem()), "A duplicate with the registered id stayed");
			helper.assertTrue(!deep(bob, state.id), "A duplicate inside a shulker box stayed");
			helper.assertTrue(!Hammer.is(carol.getMainHandItem()), "A hammer with no id stayed");
			helper.assertTrue(state.where == Where.HELD && state.key.equals(alice.getStringUUID()), "The record moved");
			leave(alice);
			leave(bob);
			leave(carol);
			done.run();
		});
	}

	private static void aTestingCopyStaysWhileItsOwnerIsCreativeAndGoesWhenTheyAreNot(GameTestHelper helper, Runnable done) {
		State state = reset();
		Vec3 at = new Vec3(helper.absolutePos(BlockPos.ZERO).getX() + 0.5, HIGH, helper.absolutePos(BlockPos.ZERO).getZ() + 240.5);
		ServerPlayer player = holder(helper, "mj-testing", at, ItemStack.EMPTY);
		player.setGameMode(GameType.CREATIVE);
		player.setItemSlot(EquipmentSlot.MAINHAND, Hammer.testing(player.getStringUUID()));
		helper.runAfterDelay(3, () -> {
			Mjolnir.sweep();
			helper.assertTrue(Hammer.is(player.getMainHandItem()), "A testing copy was taken from a creative player");
			helper.assertTrue(state.where == Where.PODIUM, "A testing copy changed the record");
			player.setGameMode(GameType.SURVIVAL);
			Mjolnir.sweep();
			helper.assertTrue(!Hammer.is(player.getMainHandItem()), "A testing copy outlived creative");
			leave(player);
			done.run();
		});
	}

	private static void aChestWithACopyIsEmptiedOfIt(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		BlockPos pos = helper.absolutePos(BlockPos.ZERO).atY(HIGH - 5).offset(0, 0, 280);
		force(level, pos, true);
		level.setBlock(pos, Blocks.CHEST.defaultBlockState(), 3);
		ChestBlockEntity chest = (ChestBlockEntity) level.getBlockEntity(pos);
		chest.setItem(0, Hammer.unique(state.id));
		helper.runAfterDelay(2, () -> {
			Mjolnir.judgeBlock(chest);
			helper.assertTrue(chest.getItem(0).isEmpty(), "A hammer sat in a chest while the record said the podium");
			chest.setLootTable(net.minecraft.world.level.storage.loot.BuiltInLootTables.SIMPLE_DUNGEON);
			Mjolnir.judgeBlock(chest);
			helper.assertTrue(chest.getLootTable() != null, "Looking for the hammer rolled the loot of a chest nobody had opened");
			chest.setLootTable(null);
			level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
			force(level, pos, false);
			done.run();
		});
	}

	private static void lavaAndTheVoidSendItBackToThePodiumUnderANewId(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		BlockPos pos = helper.absolutePos(BlockPos.ZERO).atY(HIGH - 20).offset(0, 0, 320);
		force(level, pos, true);
		level.setBlock(pos, Blocks.LAVA.defaultBlockState(), 3);
		String before = state.id;
		// Somebody who is here and has just let go of it. Were they away, one on the ground could only be a copy.
		ServerPlayer dropper = holder(helper, "mj-dropper", Vec3.atCenterOf(pos).add(0, 8, 0), ItemStack.EMPTY);
		state.heldBy(dropper.getStringUUID(), "mj-dropper", System.currentTimeMillis());
		ItemEntity item = new ItemEntity(level, pos.getX() + 0.5, pos.getY() + 0.3, pos.getZ() + 0.5, Hammer.unique(before));
		level.addFreshEntity(item);
		// Looked at right away: the sweep that runs every second may find it in the lava and send it home before long.
		Mjolnir.judgeEntity(item);
		boolean dropped = state.where == Where.DROPPED;
		boolean safe = item.isInvulnerable() || item.isPermanentlyInvulnerable();
		helper.runAfterDelay(6, () -> {
			helper.assertTrue(dropped, "A dropped hammer was not recorded as dropped");
			helper.assertTrue(safe, "A dropped hammer can be destroyed");
		});
		helper.runAfterDelay(12, () -> {
			Mjolnir.sweep();
			helper.assertTrue(state.where == Where.PODIUM && !state.id.equals(before), "Lava did not send it back under a new id");
			helper.assertTrue(item.isRemoved(), "The burning hammer is still on the ground");
			level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
		});
		helper.runAfterDelay(20, () -> {
			String second = state.id;
			state.heldBy(dropper.getStringUUID(), "mj-dropper", System.currentTimeMillis());
			ItemEntity falling = new ItemEntity(level, pos.getX() + 0.5, level.getMinY() - 5, pos.getZ() + 0.5, Hammer.unique(second));
			level.addFreshEntity(falling);
			Mjolnir.judgeEntity(falling);
			Mjolnir.sweep();
			helper.assertTrue(state.where == Where.PODIUM && !state.id.equals(second), "The void did not send it back");
			force(level, pos, false);
			leave(dropper);
			done.run();
		});
	}

	private static void aHolderAwayLongerThanTheLimitLosesIt(GameTestHelper helper, Runnable done) {
		State state = reset();
		String before = state.id;
		state.heldBy(UUID.randomUUID().toString(), "Gone", System.currentTimeMillis() - 20L * MjolnirRules.DAY_MS);
		helper.runAfterDelay(2, () -> {
			Mjolnir.sweep();
			helper.assertTrue(state.where == Where.PODIUM && !state.id.equals(before), "A hammer left for twenty days stayed away");
			done.run();
		});
	}

	private static void onlyAWorthyPlayerLiftsItFromThePodium(GameTestHelper helper, Runnable done) {
		State state = reset();
		ServerLevel level = apart(helper);
		BlockPos stand = helper.absolutePos(BlockPos.ZERO).atY(HIGH - 3).offset(0, 0, 360);
		force(level, stand, true);
		Podium.place(level, stand);
		Vec3 at = Vec3.atBottomCenterOf(stand.above());
		ServerPlayer unworthy = holder(helper, "mj-lift-a", at, ItemStack.EMPTY);
		ServerPlayer worthy = holder(helper, "mj-lift-b", at.add(2, 0, 0), ItemStack.EMPTY);
		state.setWorthy(worthy.getStringUUID(), true);
		helper.runAfterDelay(3, () -> {
			Podium.lift(unworthy, level);
			helper.assertTrue(state.where == Where.PODIUM && !carries(unworthy), "An unworthy hand lifted it");
			Podium.lift(worthy, level);
			helper.assertTrue(state.where == Where.HELD && state.key.equals(worthy.getStringUUID()), "A worthy hand could not lift it");
			helper.assertTrue(deep(worthy, state.id), "It was not given with the registered id");
			leave(unworthy);
			leave(worthy);
			level.setBlock(stand, Blocks.AIR.defaultBlockState(), 3);
			force(level, stand, false);
			done.run();
		});
	}

	private static boolean deep(ServerPlayer player, String id) {
		for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
			if (Hammer.holds(player.getInventory().getItem(i), id)) {
				return true;
			}
		}
		return false;
	}

	private static boolean carries(ServerPlayer player) {
		for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
			if (Hammer.is(player.getInventory().getItem(i))) {
				return true;
			}
		}
		return false;
	}

	private static Mob husk(ServerLevel level, Vec3 at) {
		Mob mob = EntityTypes.HUSK.create(level, EntitySpawnReason.COMMAND);
		mob.setNoAi(true);
		mob.setNoGravity(true);
		mob.setPos(at);
		level.addFreshEntity(mob);
		return mob;
	}

	private static void force(ServerLevel level, BlockPos home, boolean on) {
		List<int[]> chunks = new ArrayList<>();
		for (int dx = -1; dx <= 1; dx++) {
			for (int dz = -1; dz <= 4; dz++) {
				chunks.add(new int[] {(home.getX() >> 4) + dx, (home.getZ() >> 4) + dz});
			}
		}
		for (int[] chunk : chunks) {
			level.setChunkForced(chunk[0], chunk[1], on);
			if (on) {
				level.getChunk(chunk[0], chunk[1]);
			}
		}
	}

	private static ServerPlayer holder(GameTestHelper helper, String name, Vec3 at, ItemStack hand) {
		// The ground first: a mob put where no chunk is loaded yet can be unloaded again before anybody hits it.
		for (int dx = -1; dx <= 1; dx++) {
			for (int dz = -1; dz <= 1; dz++) {
				int cx = ((int) Math.floor(at.x) >> 4) + dx, cz = ((int) Math.floor(at.z) >> 4) + dz;
				apart(helper).setChunkForced(cx, cz, true);
				apart(helper).getChunk(cx, cz);
			}
		}
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), name), false);
		ServerPlayer player = new ServerPlayer(server, apart(helper), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, player, cookie);
		player.teleportTo(apart(helper), at.x, at.y, at.z, Set.of(), 0, 0, true);
		player.setGameMode(GameType.SURVIVAL);
		if (!hand.isEmpty()) {
			player.setItemSlot(EquipmentSlot.MAINHAND, hand);
		}
		return player;
	}

	private static void leave(ServerPlayer player) {
		player.level().getServer().getPlayerList().remove(player);
	}
}
