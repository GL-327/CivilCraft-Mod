package com.civilcraft.items.ability.songbird;

import com.civilcraft.core.config.Config;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.stats.PlayerStats;
import com.civilcraft.stats.Stat;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.HashMap;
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
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * The Songbird's Requiem without a client. Nothing here falls by itself, since a server does not move a player: the test stands in
 * for the client, moves the player down a little each tick, sets how far they have fallen and asks the game for the landing.
 * Feel, the sound and how the notes look need a person at a client.
 */
public class SongbirdTest {
	private static final int HIGH = 220;
	/** A player who has just joined cannot be hurt for three seconds. */
	private static final int PROTECTED = 70;
	private static final Map<UUID, Double> TAKEN = new HashMap<>();
	private static boolean listening;

	/** A player who has joined makes every mob far from them in the same world despawn, so these tests keep to the End, where no other test is. */
	private static ServerLevel apart(GameTestHelper helper) {
		return helper.getLevel().getServer().getLevel(Level.END);
	}

	private static Vec3 spot(GameTestHelper helper, int offset) {
		BlockPos home = helper.absolutePos(BlockPos.ZERO);
		return new Vec3(home.getX() + 0.5, HIGH, home.getZ() + 0.5 + offset);
	}

	@GameTest(maxTicks = 320)
	public void aCrouchedSlamHitsFarHarderThanAPlainOneAndCrouchingPullsDown(GameTestHelper helper) {
		listen();
		Vec3 start = spot(helper, 1200);
		ServerPlayer player = holder(helper, "songbird-slam", start);
		Mob plain = husk(player.level(), start.add(1.5, 0, 0));
		Mob crouched = husk(player.level(), start.add(-1.5, 0, 0));
		double[] pulled = new double[1];
		for (int at : new int[] {40}) {
			helper.runAfterDelay(at, () -> {
				if (!TAKEN.containsKey(plain.getUUID())) {
					player.fallDistance = 20;
					player.attack(plain);
				}
			});
		}
		helper.runAfterDelay(120, () -> player.setShiftKeyDown(true));
		for (int t = 121; t < 129; t++) {
			int at = t;
			helper.runAfterDelay(t, () -> {
				player.setPos(player.position().add(0, -0.5, 0));
				if (at == 128) {
					pulled[0] = player.getDeltaMovement().y;
				}
			});
		}
		for (int at : new int[] {165}) {
			helper.runAfterDelay(at, () -> {
				if (!TAKEN.containsKey(crouched.getUUID())) {
					crouched.setPos(player.position().add(-1.5, 0, 0));
					player.fallDistance = 20;
					player.attack(crouched);
				}
			});
		}
		helper.runAfterDelay(215, () -> {
			double low = TAKEN.getOrDefault(plain.getUUID(), 0.0);
			double high = TAKEN.getOrDefault(crouched.getUUID(), 0.0);
			System.out.println(String.format(Locale.ROOT, "[songbird] a 20 block fall: plain hit %.0f, crouched hit %.0f, pull %.2f blocks a tick", low, high, pulled[0]));
			helper.assertTrue(low > 0 && high > 0, "A hit did not land: " + low + " and " + high);
			helper.assertTrue(high > low * 2.2, "The crouched slam should hit far harder: " + low + " against " + high);
			helper.assertTrue(pulled[0] < -0.6, "Crouching in the air did not pull the fall down: " + pulled[0]);
			plain.discard();
			crouched.discard();
			leave(player);
			helper.succeed();
		});
	}

	@GameTest(maxTicks = 200)
	public void aCrouchedFallThatHitsNothingTakesTheLifeAndAPlainOneDoesNot(GameTestHelper helper) {
		Vec3 start = spot(helper, 1300);
		ServerPlayer miss = holder(helper, "songbird-miss", start);
		ServerPlayer plain = holder(helper, "songbird-plain", start.add(8, 0, 0));
		ServerPlayer wings = holder(helper, "songbird-grace", start.add(16, 0, 0));
		ServerPlayer creative = holder(helper, "songbird-creative", start.add(24, 0, 0));
		creative.setGameMode(GameType.CREATIVE);
		float[] before = new float[3];
		helper.runAfterDelay(PROTECTED - 8, () -> {
			before[0] = plain.getHealth();
			before[1] = wings.getHealth();
			before[2] = creative.getHealth();
			for (ServerPlayer each : new ServerPlayer[] {miss, wings, creative}) {
				each.setShiftKeyDown(true);
			}
		});
		for (int t = PROTECTED - 7; t < PROTECTED - 2; t++) {
			helper.runAfterDelay(t, () -> {
				for (ServerPlayer each : new ServerPlayer[] {miss, wings, creative}) {
					each.setPos(each.position().add(0, -0.5, 0));
				}
			});
		}
		helper.runAfterDelay(PROTECTED, () -> {
			helper.assertTrue(Songbird.crouchedFall(miss) && Songbird.crouchedFall(wings), "The crouched fall was not noticed");
			helper.assertTrue(!Songbird.crouchedFall(plain), "A fall nobody crouched in was counted as crouched");
			plain.fallDistance = 14;
			plain.causeFallDamage(14, 1f, plain.damageSources().fall());
			miss.fallDistance = 14;
			miss.causeFallDamage(14, 1f, miss.damageSources().fall());
			wings.fallDistance = 3.5;
			wings.causeFallDamage(3.5, 1f, wings.damageSources().fall());
			creative.fallDistance = 14;
			creative.causeFallDamage(14, 1f, creative.damageSources().fall());
		});
		helper.runAfterDelay(PROTECTED + 6, () -> {
			System.out.println(String.format(Locale.ROOT, "[songbird] a 14 block fall: plain %.1f of %.1f health left, crouched %.1f, short crouched fall %.1f", plain.getHealth(), before[0], miss.getHealth(), wings.getHealth()));
			helper.assertTrue(plain.isAlive() && plain.getHealth() < before[0], "A plain fall should hurt and not kill");
			helper.assertTrue(!miss.isAlive() || miss.getHealth() <= 0, "A crouched fall of 14 blocks that hit nothing should kill");
			helper.assertTrue(wings.isAlive() && wings.getHealth() > before[1] - 4, "A short crouched fall should cost next to nothing: " + wings.getHealth());
			helper.assertTrue(creative.isAlive() && creative.getHealth() >= before[2], "Creative mode was punished");
			leave(plain);
			leave(wings);
			leave(creative);
			leave(miss);
			helper.succeed();
		});
	}

	@GameTest(maxTicks = 200)
	public void useThrowsYouUpOnceAndTheFallAfterItCountsAsCrouched(GameTestHelper helper) {
		Vec3 start = spot(helper, 1400);
		ServerPlayer player = holder(helper, "songbird-launch", start);
		helper.runAfterDelay(3, () -> {
			helper.assertTrue(press(player), "The launch did nothing");
			helper.assertTrue(player.getDeltaMovement().y > 1.2, "It did not throw anybody up: " + player.getDeltaMovement().y);
			helper.assertTrue(Songbird.crouchedFall(player), "The fall after a launch is not counted as crouched");
			helper.assertTrue(!press(player), "It launched twice inside the cooldown");
		});
		helper.runAfterDelay(PROTECTED, () -> {
			player.setPos(player.position().add(0, 1, 0));
			player.fallDistance = 14;
			player.causeFallDamage(14, 1f, player.damageSources().fall());
		});
		helper.runAfterDelay(PROTECTED + 6, () -> {
			helper.assertTrue(!player.isAlive() || player.getHealth() <= 0, "Landing a launch from 14 blocks up without a slam should kill");
			leave(player);
			helper.succeed();
		});
	}

	@GameTest(maxTicks = 200)
	public void theSwitchTurnsTheWholeThingOff(GameTestHelper helper) {
		Vec3 start = spot(helper, 1500);
		ServerPlayer player = holder(helper, "songbird-off", start);
		helper.runAfterDelay(PROTECTED - 8, () -> player.setShiftKeyDown(true));
		for (int t = PROTECTED - 7; t < PROTECTED - 2; t++) {
			helper.runAfterDelay(t, () -> player.setPos(player.position().add(0, -0.5, 0)));
		}
		helper.runAfterDelay(PROTECTED, () -> {
			helper.assertTrue(Songbird.crouchedFall(player), "The crouched fall was not noticed with the switch on");
			Config.get().songbird = false;
			try {
				helper.assertTrue(!press(player), "It launched with the switch off");
				player.fallDistance = 14;
				float health = player.getHealth();
				player.causeFallDamage(14, 1f, player.damageSources().fall());
				helper.assertTrue(player.isAlive(), "A plain fall killed somebody with the switch off");
				helper.assertTrue(health - player.getHealth() < 0.9 * health, "The miss still took its share with the switch off");
			} finally {
				Config.get().songbird = true;
			}
			leave(player);
			helper.succeed();
		});
	}

	@GameTest(maxTicks = 100)
	public void aKillWhistlesOnceForMobsAndPlayersAndOnlyWithTheRequiemInHand(GameTestHelper helper) {
		Vec3 start = spot(helper, 1600);
		ServerPlayer killer = holder(helper, "songbird-killer", start);
		ServerPlayer victim = holder(helper, "songbird-victim", start.add(2, 0, 0));
		int[] count = new int[1];
		helper.runAfterDelay(3, () -> {
			count[0] = Songbird.whistles();
			Mob first = husk(killer.level(), start.add(0, 0, 2));
			Damage.deal(first, killer, Hit.trueDamage(1_000_000).ignoringIFrames());
			helper.assertTrue(!first.isAlive(), "The mob did not die");
			helper.assertTrue(Songbird.whistles() == count[0] + 1, "A mob kill should whistle exactly once: " + (Songbird.whistles() - count[0]));
		});
		helper.runAfterDelay(6, () -> {
			// A fresh player cannot be killed for three seconds and the server may have player against player off, so the death is announced
			// the way the damage code announces it.
			count[0] = Songbird.whistles();
			DamageEvents.PLAYER_KILLED.invoker().killed(victim, killer, victim.damageSources().playerAttack(killer));
			helper.assertTrue(Songbird.whistles() == count[0] + 1, "A player kill should whistle exactly once: " + (Songbird.whistles() - count[0]));
		});
		helper.runAfterDelay(9, () -> {
			count[0] = Songbird.whistles();
			killer.setItemSlot(EquipmentSlot.MAINHAND, net.minecraft.world.item.ItemStack.EMPTY);
			Mob second = husk(killer.level(), start.add(0, 0, 3));
			Damage.deal(second, killer, Hit.trueDamage(1_000_000).ignoringIFrames());
			helper.assertTrue(!second.isAlive(), "The second mob did not die");
			helper.assertTrue(Songbird.whistles() == count[0], "It whistled with something else in hand");
			leave(killer);
			leave(victim);
			helper.succeed();
		});
	}

	private static void listen() {
		if (!listening) {
			listening = true;
			// A critical hit is taken back to what the same blow would have been without it, so luck does not decide the test.
			DamageEvents.BEFORE_HIT.register(strike -> {
				ServerPlayer by = strike.player();
				double crit = strike.crit() && by != null ? 1 + PlayerStats.get(by, Stat.CRIT_DAMAGE) / 100 : 1;
				TAKEN.merge(strike.victim().getUUID(), strike.unabsorbed() / crit, Math::max);
			});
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

	private static ServerPlayer holder(GameTestHelper helper, String name, Vec3 at) {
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
		Skills.setLevel(player, Skill.COMBAT, 60);
		player.setItemSlot(EquipmentSlot.MAINHAND, CustomItems.stack(Songbird.MACE, 1));
		return player;
	}

	private static void leave(ServerPlayer player) {
		player.level().getServer().getPlayerList().remove(player);
	}
}
