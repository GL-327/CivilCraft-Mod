package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** The One That Got Away: it slaps, and every third slap on the same target sends it flying. */
final class Slap {
	static final double THIRD = 1.5;
	private static final int WATER = 0x8FD6F2;
	private static final double AWAY = 1.75;
	private static final double UP = 0.85;

	private static final PlayerState<Calls> SLAPS = PlayerState.of(Calls::new);

	private Slap() {
	}

	static void init() {
		DamageEvents.BEFORE_HIT.register(Slap::onStrike);
	}

	private static void onStrike(Strike strike) {
		if (!Swings.full(strike, City.TUNA)) {
			return;
		}
		ServerPlayer player = strike.player();
		LivingEntity victim = strike.victim();
		Calls slaps = SLAPS.get(player);
		long now = Tasks.tick();
		if (slaps.next(victim.getUUID(), now) == Calls.LAST) {
			strike.multiply(THIRD);
		}
		strike.onLand(() -> slap(player, victim, slaps.hit(victim.getUUID(), now)));
	}

	private static void slap(ServerPlayer player, LivingEntity victim, int count) {
		ServerLevel level = player.level();
		Vec3 chest = victim.position().add(0, victim.getBbHeight() * 0.6, 0);
		Sfx.play(level, chest, count % 2 == 0 ? SoundEvents.COD_FLOP : SoundEvents.SALMON_FLOP, 1.4f, 0.55f + count * 0.12f);
		Sfx.play(level, chest, SoundEvents.PLAYER_SPLASH, 0.35f, 1.5f);
		level.sendParticles(ParticleTypes.SPLASH, chest.x, chest.y, chest.z, 14, 0.3, 0.3, 0.3, 0.1);
		if (count < Calls.LAST) {
			return;
		}
		Vec3 way = victim.position().subtract(player.position()).multiply(1, 0, 1);
		Vec3 dir = way.lengthSqr() < 0.01 ? Vec3.directionFromRotation(0, player.getYRot()) : way.normalize();
		swipe(level, chest, dir);
		City.shout(level, chest.add(0, 1.2, 0), "&b&lSlap!", 1.9f, 24);
		Sfx.play(level, chest, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.2f, 0.6f);
		Sfx.play(level, chest, SoundEvents.GENERIC_SPLASH, 0.9f, 0.9f);
		Fx.burst(level, chest, 1.8, WATER, 10, 16, "resin_drop");
		Fx.ring(level, chest, 1.8, WATER, 9);
		// One tick later, or the hit's own small push would replace it.
		boolean heavy = Gear.resistsControl(victim);
		Tasks.later(1, () -> fling(level, victim, heavy ? dir.scale(0.45).add(0, 0.12, 0) : dir.scale(AWAY).add(0, UP, 0), heavy));
	}

	private static void fling(ServerLevel level, LivingEntity victim, Vec3 speed, boolean heavy) {
		if (!victim.isAlive() || victim.isRemoved() || victim.level() != level) {
			return;
		}
		victim.stopRiding();
		victim.setDeltaMovement(speed);
		victim.needsSync = true;
		if (victim instanceof ServerPlayer hit) {
			hit.connection.send(new ClientboundSetEntityMotionPacket(hit));
		}
		if (!heavy) {
			Fx.trail(victim, WATER, 22);
			for (int i = 2; i < 20; i += 3) {
				Tasks.later(i, () -> {
					if (victim.isAlive() && victim.level() == level) {
						level.sendParticles(ParticleTypes.FISHING, victim.getX(), victim.getY(0.5), victim.getZ(), 5, 0.25, 0.25, 0.25, 0.03);
					}
				});
			}
		}
	}

	/** The fish once more, twice as long, right across the target. */
	private static void swipe(ServerLevel level, Vec3 at, Vec3 dir) {
		float yaw = (float) Math.toDegrees(Math.atan2(dir.x, dir.z));
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 1).javaOnly();
		Vec3 tail = dir.scale(-2.6);
		ItemDisplayElement fish = scene.add(Displays.viewRange(Parts.thing(City.TUNA, sweep(tail, yaw, 95, 1.5f)), 0.8f));
		scene.at(1, () -> scene.tween(fish, Parts.own(sweep(tail, yaw, 30, 1.7f)), 2));
		scene.at(3, () -> scene.tween(fish, Parts.own(sweep(tail, yaw, -40, 1.7f)), 2));
		scene.at(5, () -> scene.tween(fish, Parts.own(sweep(tail, yaw, -105, 1.5f)), 2));
		scene.at(8, () -> scene.tween(fish, Parts.own(sweep(tail, yaw, -120, 0.02f)), 4));
		scene.lifetime(13).start();
	}

	/** The fish lying flat, held by its tail and turned to one side of the blow. */
	private static Xf sweep(Vec3 tail, float yaw, float side, float size) {
		return Xf.at(tail).rotY(yaw + side).rotX(90).scale(size).pivot(0, -0.8f, 0);
	}
}
