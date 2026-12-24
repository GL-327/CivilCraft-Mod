package com.civilcraft.vfx;

import com.civilcraft.stats.damage.DamageEvents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/** Death is reatomisation: the body turns to smoke and ash where it fell. */
public final class BodySmoke {
	private BodySmoke() {
	}

	public static void init() {
		DamageEvents.PLAYER_KILLED.register((victim, killer, cause) -> at(victim.level(), victim.position()));
	}

	/** A burst of smoke and ash where the body was. Packets only. */
	public static void at(ServerLevel level, Vec3 where) {
		level.sendParticles(ParticleTypes.LARGE_SMOKE, where.x, where.y + 1, where.z, 40, 0.35, 0.6, 0.35, 0.03);
		level.sendParticles(ParticleTypes.ASH, where.x, where.y + 1, where.z, 60, 0.5, 0.7, 0.5, 0.02);
	}
}
