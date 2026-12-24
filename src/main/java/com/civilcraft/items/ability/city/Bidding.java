package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Going, Going, Gone: hits on one target are bids. The third is called with a gavel the size of a cart and the lot is sold. */
final class Bidding {
	static final double SOLD = 3;
	private static final int GOLD = 0xFFC94A;
	private static final int RED = 0xD8412F;
	private static final float SIZE = 2.4f;
	/** From the end of the handle to the middle of the head and from there to one face, in blocks at that size. */
	private static final double HANDLE = 1.69 * SIZE;
	private static final double HEAD = 0.58 * SIZE;
	private static final int FALL = 4;
	private static final SoundEvent KNOCK = City.sound("block.wood.place");

	private static final PlayerState<Calls> CALLS = PlayerState.of(Calls::new);

	private Bidding() {
	}

	static void init() {
		DamageEvents.BEFORE_HIT.register(Bidding::onStrike);
	}

	private static void onStrike(Strike strike) {
		if (!Swings.full(strike, City.GAVEL)) {
			return;
		}
		ServerPlayer player = strike.player();
		LivingEntity victim = strike.victim();
		Calls calls = CALLS.get(player);
		long now = Tasks.tick();
		if (calls.next(victim.getUUID(), now) == Calls.LAST) {
			strike.multiply(SOLD);
		}
		strike.onLand(() -> call(player, victim, calls.hit(victim.getUUID(), now)));
	}

	private static void call(ServerPlayer player, LivingEntity victim, int bid) {
		ServerLevel level = player.level();
		Vec3 top = victim.position().add(0, victim.getBbHeight(), 0);
		if (bid < Calls.LAST) {
			City.shout(level, top.add(0, 0.7, 0), bid == 1 ? "&6Going once" : "&6&lGoing twice", bid == 1 ? 1.1f : 1.5f, 26);
			for (int i = 0; i < bid; i++) {
				Tasks.later(1 + i * 4, () -> knock(level, top, 0.8f));
			}
			Fx.ring(level, victim.position().add(0, 0.1, 0), 1 + bid * 0.5, GOLD, 9);
			return;
		}
		sold(level, player, victim, top);
	}

	private static void knock(ServerLevel level, Vec3 at, float pitch) {
		Sfx.play(level, at, KNOCK, 1.4f, pitch * 0.75f);
		Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BASEDRUM.value(), 1f, pitch);
	}

	private static void sold(ServerLevel level, ServerPlayer player, LivingEntity victim, Vec3 top) {
		Vec3 way = top.subtract(player.position()).multiply(1, 0, 1);
		way = way.lengthSqr() < 0.01 ? Vec3.directionFromRotation(0, player.getYRot()) : way.normalize();
		float yaw = (float) Math.toDegrees(Math.atan2(way.x, way.z));
		Vec3 feet = victim.position();
		Scene scene = Scene.at(level, top).budget(SceneVfx.Kind.ESSENTIAL, 2).javaOnly();
		Vec3 grip = way.scale(-HANDLE).add(0, HEAD - 0.15, 0);
		ItemDisplayElement gavel = scene.add(Displays.viewRange(Parts.thing(City.GAVEL, swing(grip, yaw, -35)), 0.8f));
		scene.at(1, () -> scene.tween(gavel, Parts.own(swing(grip, yaw, 15)), 2));
		scene.at(3, () -> scene.tween(gavel, Parts.own(swing(grip, yaw, 90)), 2));
		scene.at(FALL + 1, () -> land(level, scene, top, feet));
		scene.at(FALL + 3, () -> scene.tween(gavel, Parts.own(swing(grip.add(0, 0.35, 0), yaw, 78)), 3));
		scene.at(FALL + 6, () -> scene.tween(gavel, Parts.own(swing(grip, yaw, 90)), 3));
		scene.at(FALL + 11, () -> scene.tween(gavel, Parts.own(swing(grip, yaw, 90).scale(0.01f)), 5));
		scene.lifetime(46).start();
		Sfx.play(level, top, SoundEvents.PLAYER_ATTACK_SWEEP, 1.2f, 0.5f);
	}

	/** The gavel held at the end of its handle, 0 upright and 90 lying the way of the blow. */
	private static Xf swing(Vec3 grip, float yaw, float down) {
		return Xf.at(grip).rotY(yaw).rotX(down).rotY(90).scale(SIZE).pivot(0, -0.8125f, 0);
	}

	private static void land(ServerLevel level, Scene scene, Vec3 top, Vec3 feet) {
		City.shout(level, top.add(0, 1.1, 0), "&c&lSold!", 2.3f, 34);
		knock(level, top, 0.55f);
		Sfx.play(level, top, SoundEvents.ANVIL_LAND, 0.55f, 0.6f);
		Sfx.play(level, top, SoundEvents.MACE_SMASH_GROUND_HEAVY, 1f, 0.9f);
		Sfx.play(level, top, SoundEvents.VILLAGER_CELEBRATE, 0.9f, 1f);
		Sfx.risingChime(level, top, 4, 2, 1.2f);
		Fx.impact(level, feet.add(0, 0.1, 0), 1, GOLD);
		Fx.crack(level, feet, 2.4, RED, 30);
		Fx.burst(level, top, 2.2, GOLD, 14, 18, "spark");
		level.sendParticles(ParticleTypes.WAX_ON, top.x, top.y, top.z, 24, 0.6, 0.5, 0.6, 4);
		Viewers.ring(level, feet.add(0, 0.2, 0), 2.2, Viewers.dust(GOLD, 1.4f), 26);

		ItemDisplayElement tag = scene.add(Displays.viewRange(Parts.lit("sold_tag", Xf.at(0, 0.2, 0).scale(0.2f)), 0.8f));
		int start = scene.age();
		for (int i = 1; i <= 5; i++) {
			int step = i;
			scene.at(start + 1 + (i - 1) * 3, () -> scene.tween(tag, Xf.at(0, 0.3 + 3.2 * Math.sin(step / 5.0 * Math.PI / 2), 0).rotY(step * 108).rotZ(12).scale(Math.min(1.25f, 0.5f + step * 0.2f)), 3));
		}
		scene.at(start + 17, () -> scene.tween(tag, Xf.at(0, 3.55, 0).rotY(620).rotZ(-6).scale(1.2f), 12));
		scene.at(start + 31, () -> scene.tween(tag, Xf.at(0, 5, 0).rotY(720).scale(0.02f), 8));
	}
}
