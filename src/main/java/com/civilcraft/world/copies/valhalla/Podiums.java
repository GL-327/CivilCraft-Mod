package com.civilcraft.world.copies.valhalla;

import com.civilcraft.items.ability.mjolnir.Mjolnir;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.State;
import com.civilcraft.items.ability.mjolnir.Podium;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;

/** Puts Mjolnir's podium on the hall's podium spot, once per world. */
public final class Podiums {
	private Podiums() {
	}

	/**
	 * Call it with the Valhalla world when a player is in it or it loads. It does nothing when the hall has no podium spot yet or
	 * when Mjolnir's record already holds a podium that still stands. Safe to call every tick.
	 */
	public static void ensure(ServerLevel level) {
		BlockPos spot = Zones.at(Zones.PODIUM);
		if (spot == null || stands(Mjolnir.state())) {
			return;
		}
		Podium.place(level, spot);
	}

	private static boolean stands(State state) {
		if (state.podiumDimension.isBlank()) {
			return false;
		}
		ServerLevel old = Mjolnir.level(state.podiumDimension);
		BlockPos pos = new BlockPos(state.podiumX, state.podiumY, state.podiumZ);
		return old != null && (!old.isLoaded(pos) || !old.getBlockState(pos).is(Blocks.AIR));
	}
}
