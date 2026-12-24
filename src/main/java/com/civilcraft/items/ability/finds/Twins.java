package com.civilcraft.items.ability.finds;

import com.civilcraft.core.Tasks;
import com.civilcraft.gather.Breeding;
import com.civilcraft.vfx.Sfx;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.animal.Animal;
import org.jspecify.annotations.Nullable;

/** Twin Bell: whoever carries it gets two young where there would have been one. What lays an egg or carries its young first is left alone. */
final class Twins {
	private Twins() {
	}

	static void init() {
		Breeding.BRED.register(Twins::bred);
	}

	private static void bred(ServerPlayer player, Animal parent, Animal partner, @Nullable AgeableMob young) {
		if (young == null || !(parent.level() instanceof ServerLevel level) || !Finds.carries(player, Finds.TWIN)) {
			return;
		}
		AgeableMob second = parent.getBreedOffspring(level, partner);
		if (second == null) {
			return;
		}
		second.setBaby(true);
		second.snapTo(partner.getX(), partner.getY(), partner.getZ(), 0, 0);
		level.addFreshEntityWithPassengers(second);
		level.sendParticles(ParticleTypes.HEART, partner.getX(), partner.getY() + 0.8, partner.getZ(), 4, 0.4, 0.3, 0.4, 0);
		Sfx.play(level, parent.position(), SoundEvents.NOTE_BLOCK_BELL.value(), 0.9f, 1.1f);
		Tasks.later(6, () -> Sfx.play(level, partner.position(), SoundEvents.NOTE_BLOCK_BELL.value(), 0.9f, 1.1f));
	}
}
