package com.civilcraft.items.ability.trident;

import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.stats.Mana;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/**
 * Poseidon's Trident without a client. The test stands in for one: each tick it moves the player by the speed the server
 * sent, which is all a client does with a run. Feel, pictures and the pose need the client test, {@code -Ptests=tour-trident}.
 */
public class TridentTest {
	private static final int HIGH = 220;
	private static final Map<UUID, Double> TAKEN = new HashMap<>();
	private static boolean listening;

	/** A player who has joined makes every mob far from them in the same world despawn, so these tests keep to the End, where no other test is. */
	private static ServerLevel apart(GameTestHelper helper) {
		return helper.getLevel().getServer().getLevel(Level.END);
	}

	@GameTest(maxTicks = 200)
	public void itSpeedsUpInAStraightLineUntilTheButtonComesUp(GameTestHelper helper) {
		ServerLevel level = apart(helper);
		BlockPos home = helper.absolutePos(BlockPos.ZERO);
		Vec3 start = new Vec3(home.getX() + 0.5, HIGH, home.getZ() + 0.5);
		force(level, home, 16, true);
		ServerPlayer player = holder(helper, "trident-line", start, 0, 0);
		Mob post = husk(level, start.add(0, 0, 14));
		List<Double> speeds = new ArrayList<>();
		double[] mana = new double[1];
		helper.runAfterDelay(3, () -> {
			mana[0] = Mana.current(player);
			helper.assertTrue(press(player), "The trident did not start");
		});
		for (int t = 4; t < 74; t++) {
			int at = t;
			helper.runAfterDelay(t, () -> {
				if (at == 30) {
					player.setYRot(90);
				}
				Vec3 speed = player.getDeltaMovement();
				player.setPos(player.position().add(speed));
				if (at % 10 == 0) {
					speeds.add(speed.length() * 20);
				}
			});
		}
		helper.runAfterDelay(74, () -> {
			System.out.println(String.format(Locale.ROOT, "[trident] blocks a second %s, mana %.0f to %.0f, went %.0f blocks", speeds.stream().map(Math::round).toList(),
				mana[0], Mana.current(player), player.getZ() - start.z));
			for (int i = 1; i < speeds.size(); i++) {
				helper.assertTrue(speeds.get(i) > speeds.get(i - 1), "It did not get faster: " + speeds);
			}
			helper.assertTrue(speeds.getLast() > 45, "Three and a half seconds should be fast: " + speeds);
			helper.assertTrue(Math.abs(player.getX() - start.x) < 0.01, "It turned when its holder looked away");
			helper.assertTrue(Headlong.flying(player) && player.isAutoSpinAttack(), "It stopped while the button was down");
			helper.assertTrue(Mana.current(player) < mana[0] - 100, "It cost next to nothing");
			helper.assertTrue(!post.isAlive() || post.getHealth() < post.getMaxHealth(), "It went past an enemy without a scratch");
			player.stopUsingItem();
		});
		helper.runAfterDelay(77, () -> {
			helper.assertTrue(!Headlong.flying(player) && !player.isAutoSpinAttack(), "It went on after the button came up");
			leave(player);
			force(level, home, 16, false);
			helper.succeed();
		});
	}

	@GameTest(maxTicks = 200)
	public void itLandsOnACrowdAndNeedsAFreshPress(GameTestHelper helper) {
		ServerLevel level = apart(helper);
		BlockPos home = helper.absolutePos(BlockPos.ZERO).offset(0, 0, 400);
		force(level, home, 1, true);
		int floor = HIGH - 60;
		for (int x = -8; x <= 8; x++) {
			for (int z = -8; z <= 8; z++) {
				level.setBlock(new BlockPos(home.getX() + x, floor, home.getZ() + z), Blocks.STONE.defaultBlockState(), 2);
			}
		}
		Vec3 start = new Vec3(home.getX() + 0.5, HIGH, home.getZ() + 0.5);
		ServerPlayer player = holder(helper, "trident-land", start, 0, 90);
		List<Mob> crowd = new ArrayList<>();
		for (int i = -1; i <= 1; i++) {
			crowd.add(husk(level, new Vec3(start.x + i * 3, floor + 1, start.z + 2)));
		}
		float[] health = new float[1];
		int[] landed = {-1};
		helper.runAfterDelay(3, () -> {
			health[0] = player.getHealth();
			helper.assertTrue(press(player), "The trident did not start");
		});
		// Every tick is planned here and none from inside another: the runner cannot take new steps while it is running one.
		for (int t = 4; t < 170; t++) {
			int now = t;
			helper.runAfterDelay(t, () -> {
				if (landed[0] < 0) {
					if (Headlong.flying(player)) {
						player.setPos(player.position().add(player.getDeltaMovement()));
						return;
					}
					landed[0] = now;
					System.out.println(String.format(Locale.ROOT, "[trident] landed %.1f above the floor", player.getY() - floor - 1));
					helper.assertTrue(player.getY() >= floor + 0.9, "It went through the floor");
					helper.assertTrue(player.getHealth() >= health[0], "The landing hurt its holder");
					for (Mob mob : crowd) {
						helper.assertTrue(!mob.isAlive() || mob.getHealth() < mob.getMaxHealth(), "Somebody in the crowd was not touched");
					}
					return;
				}
				int since = now - landed[0];
				if (since <= 40 && since % 4 == 0) {
					// A client that keeps the button down asks again every four ticks.
					helper.assertTrue(!press(player), "It took off again from the same press");
				} else if (since == 60) {
					helper.assertTrue(press(player), "A fresh press did nothing");
					player.stopUsingItem();
				} else if (since == 64) {
					leave(player);
					for (Mob mob : crowd) {
						mob.discard();
					}
					force(level, home, 1, false);
					helper.succeed();
				}
			});
		}
	}

	@GameTest(maxTicks = 60)
	public void itReadsTheFishingLevelAndGivesBreath(GameTestHelper helper) {
		listen();
		Vec3 at = Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO).offset(0, 0, 800).atY(HIGH));
		ServerPlayer player = holder(helper, "trident-skill", at, 0, 0);
		helper.runAfterDelay(3, () -> {
			double low = blow(player, 1);
			double high = blow(player, 50);
			System.out.println(String.format(Locale.ROOT, "[trident] one blow: %.0f at Fishing 1, %.0f at Fishing 50", low, high));
			double want = (1 + 50 * 0.25) / (1 + 0.25);
			helper.assertTrue(Math.abs(high / low - want) < 0.35, "Fishing 50 should hit " + want + " times as hard as 1, it is " + high / low);
			player.setAirSupply(5);
			Abilities.fire(player, Trigger.PASSIVE, AbilityContext.NONE);
			helper.assertTrue(player.getAirSupply() == player.getMaxAirSupply() && player.hasEffect(MobEffects.WATER_BREATHING), "No air");
			leave(player);
			helper.succeed();
		});
	}

	private static double blow(ServerPlayer player, int fishing) {
		Skills.setLevel(player, Skill.FISHING, fishing);
		Mob dummy = husk(player.level(), player.position().add(1.5, 0, 0));
		TAKEN.remove(dummy.getUUID());
		Damage.deal(dummy, player, Hit.melee(Damage.meleeBase(player)).ignoringIFrames().knockback(0));
		dummy.discard();
		return TAKEN.getOrDefault(dummy.getUUID(), 0.0);
	}

	private static void listen() {
		if (!listening) {
			listening = true;
			DamageEvents.BEFORE_HIT.register(strike -> TAKEN.put(strike.victim().getUUID(), strike.crit() ? Double.NaN : strike.unabsorbed()));
		}
	}

	private static boolean press(ServerPlayer player) {
		return Abilities.fire(player, Trigger.RIGHT_CLICK, AbilityContext.NONE);
	}

	private static Mob husk(ServerLevel level, Vec3 at) {
		Mob mob = EntityTypes.HUSK.create(level, EntitySpawnReason.COMMAND);
		mob.setNoAi(true);
		mob.setNoGravity(true);
		mob.setPos(at);
		level.addFreshEntity(mob);
		return mob;
	}

	private static void force(ServerLevel level, BlockPos home, int chunks, boolean on) {
		for (int dx = -1; dx <= 1; dx++) {
			for (int dz = -1; dz <= chunks; dz++) {
				level.setChunkForced((home.getX() >> 4) + dx, (home.getZ() >> 4) + dz, on);
				if (on) {
					level.getChunk((home.getX() >> 4) + dx, (home.getZ() >> 4) + dz);
				}
			}
		}
	}

	private static ServerPlayer holder(GameTestHelper helper, String name, Vec3 at, float yaw, float pitch) {
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), name), false);
		ServerPlayer player = new ServerPlayer(server, apart(helper), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, player, cookie);
		player.teleportTo(apart(helper), at.x, at.y, at.z, Set.of(), yaw, pitch, true);
		Skills.setLevel(player, Skill.FISHING, 50);
		player.setItemSlot(EquipmentSlot.MAINHAND, CustomItems.stack(Headlong.TRIDENT, 1));
		return player;
	}

	private static void leave(ServerPlayer player) {
		player.level().getServer().getPlayerList().remove(player);
	}
}
