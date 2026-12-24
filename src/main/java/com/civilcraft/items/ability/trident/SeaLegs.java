package com.civilcraft.items.ability.trident;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Wave;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.Vec3;

/** What the trident does when it is not flying: breath for its holder and a whirlpool wherever they point. */
public final class SeaLegs {
	private static final int BREATH_TICKS = 60;
	private static final double REACH = 24;
	private static final double RADIUS = 7;
	private static final int POOL_TICKS = 60;
	private static final int PULL_EVERY = 4;
	private static final int BITE_EVERY = 12;
	private static final double BITE = 0.5;
	private static final double SPOUT = 3;

	private SeaLegs() {
	}

	/** Once a second while it is held: air for as long as it is, and clear sight below the surface. */
	public static boolean breathe(AbilityUse use) {
		ServerPlayer player = use.player();
		player.setAirSupply(player.getMaxAirSupply());
		player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, BREATH_TICKS, 0, true, false, true));
		if (player.isInWater()) {
			player.addEffect(new MobEffectInstance(MobEffects.CONDUIT_POWER, BREATH_TICKS, 0, true, false, true));
		}
		return true;
	}

	/** Opens where the player looks, drags in what is near for three seconds and then throws it all up. */
	public static boolean whirlpool(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = player.level();
		Vec3 eye = player.getEyePosition();
		Vec3 at = level.clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(REACH)), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, player)).getLocation();
		Sfx.play(level, at, SoundEvents.TRIDENT_RIPTIDE_1.value(), 1f, 0.6f);
		Fx.circle(level, at, RADIUS, Headlong.SEA, POOL_TICKS);
		for (int t = PULL_EVERY; t < POOL_TICKS; t += PULL_EVERY) {
			int age = t;
			Tasks.later(t, () -> churn(player, level, at, age));
		}
		Tasks.later(POOL_TICKS, () -> spout(player, level, at));
		return true;
	}

	private static boolean gone(ServerPlayer player, ServerLevel level) {
		return player.hasDisconnected() || !player.isAlive() || player.level() != level;
	}

	private static void churn(ServerPlayer player, ServerLevel level, Vec3 at, int age) {
		if (gone(player, level)) {
			return;
		}
		// Three arms that wind inward and turn faster as the pool tightens.
		for (int arm = 0; arm < 3; arm++) {
			for (int i = 0; i < 10; i++) {
				double out = RADIUS * (1 - i / 11.0);
				double turn = age * (0.12 + age * 0.0012) + arm * Math.PI * 2 / 3 + i * 0.35;
				Vec3 drop = at.add(Math.cos(turn) * out, 0.25 + i * 0.03, Math.sin(turn) * out);
				level.sendParticles(ParticleTypes.SPLASH, drop.x, drop.y, drop.z, 2, 0.1, 0.02, 0.1, 0);
				level.sendParticles(ParticleTypes.BUBBLE_POP, drop.x, drop.y + 0.1, drop.z, 1, 0.1, 0, 0.1, 0);
			}
		}
		boolean bite = age % BITE_EVERY == 0;
		if (bite) {
			Sfx.play(level, at, SoundEvents.PLAYER_SWIM, 1f, 0.5f + age * 0.012f);
			Fx.ring(level, at.add(0, 0.1, 0), RADIUS * (1 - age / 90.0), Headlong.SEA, 10, "ring_segment");
		}
		for (LivingEntity enemy : Gear.nearby(level, at, RADIUS, Gear.enemies(player))) {
			Vec3 in = at.subtract(enemy.position()).multiply(1, 0, 1);
			double far = in.length();
			if (far > 0.8) {
				Vec3 pull = in.scale(1 / far);
				Vec3 round = new Vec3(-pull.z, 0, pull.x);
				double grip = Gear.resistsControl(enemy) ? 0.08 : 0.34;
				Vec3 flow = pull.scale(grip).add(round.scale(grip * 0.7));
				enemy.setDeltaMovement(flow.x, Math.min(0.05, enemy.getDeltaMovement().y), flow.z);
				enemy.needsSync = true;
			}
			if (bite) {
				Damage.deal(enemy, player, Hit.melee(Damage.meleeBase(player) * BITE).ignoringIFrames().knockback(0));
			}
		}
	}

	private static void spout(ServerPlayer player, ServerLevel level, Vec3 at) {
		if (gone(player, level)) {
			return;
		}
		Fx.pillar(level, at, 9, 1.6, Headlong.FOAM, 16);
		Vfx.nova(level, at.add(0, 0.6, 0), 3, Headlong.SEA);
		Wave.ring(level, at.add(0, 0.15, 0), RADIUS * 0.8, Headlong.FOAM, 14);
		Sfx.play(level, at, SoundEvents.TRIDENT_RIPTIDE_3.value(), 1.1f, 0.7f);
		Sfx.play(level, at, SoundEvents.GENERIC_SPLASH, 1.4f, 0.6f);
		for (int i = 0; i < 9; i++) {
			double height = i;
			Tasks.later(i / 2, () -> level.sendParticles(ParticleTypes.SPLASH, at.x, at.y + height, at.z, 30, 0.6, 0.4, 0.6, 0.1));
		}
		for (LivingEntity enemy : Gear.nearby(level, at, RADIUS * 0.6, Gear.enemies(player))) {
			Damage.deal(enemy, player, Hit.melee(Damage.meleeBase(player) * SPOUT).ignoringIFrames().knockback(0));
			if (!Gear.resistsControl(enemy)) {
				enemy.setDeltaMovement(enemy.getDeltaMovement().x * 0.3, 1.1, enemy.getDeltaMovement().z * 0.3);
				enemy.needsSync = true;
			}
		}
	}
}
