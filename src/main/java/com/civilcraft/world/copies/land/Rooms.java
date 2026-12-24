package com.civilcraft.world.copies.land;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.SnowAndFreezeFeature;
import org.jspecify.annotations.Nullable;

/**
 * Keeps what the game itself plants in a copy off the places that stand there. A tree next to a house may hang over its yard, but it does not
 * grow into the rooms, and none starts on a floor: its trunk would go when the house is built and its leaves would stay in the air next door.
 */
public final class Rooms {
	/** The places near the chunk this thread is planting, or nothing. */
	private static final ThreadLocal<Dresser.@Nullable Taken> NEAR = new ThreadLocal<>();

	private Rooms() {
	}

	/** Runs what plants a chunk with the places near it kept free. */
	public static void keep(Dresser.Taken taken, Runnable plant) {
		if (!taken.any()) {
			plant.run();
			return;
		}
		NEAR.set(taken);
		try {
			plant.run();
		} finally {
			NEAR.remove();
		}
	}

	/** Whether a block would stand in a room of a place. */
	public static boolean inside(BlockPos pos) {
		Dresser.Taken taken = NEAR.get();
		return taken != null && pos.getY() <= taken.under(pos.getX(), pos.getZ());
	}

	/** Whether something of the game would start on a place or right beside it. Snow and ice are laid over a whole chunk and start at its corner. */
	public static boolean starts(Feature feature, BlockPos pos) {
		Dresser.Taken taken = NEAR.get();
		return taken != null && !(feature instanceof SnowAndFreezeFeature) && taken.at(pos.getX(), pos.getZ());
	}
}
