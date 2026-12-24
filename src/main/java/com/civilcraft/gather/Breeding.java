package com.civilcraft.gather;

import com.civilcraft.CivilCraft;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.EventFactory;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.animal.Animal;
import org.jspecify.annotations.Nullable;

/** A player's animals produced a baby. */
public final class Breeding {
	@FunctionalInterface
	public interface BredListener {
		/** {@code young} is what is about to come into the world, or null when an egg or a pregnancy comes first. */
		void bred(ServerPlayer player, Animal parent, Animal partner, @Nullable AgeableMob young);
	}

	public static final Event<BredListener> BRED = EventFactory.createArrayBacked(BredListener.class, listeners -> (player, parent, partner, young) -> {
		for (BredListener listener : listeners) {
			try {
				listener.bred(player, parent, partner, young);
			} catch (RuntimeException e) {
				CivilCraft.LOGGER.error("Breeding listener failed", e);
			}
		}
	});

	private Breeding() {
	}
}
