package com.civilcraft.world.labs;

import com.civilcraft.world.warp.Warp;
import java.util.List;
import net.minecraft.world.phys.Vec3;

/** A running doorway is an open tunnel: it pulls at the ground round it as hard as one, falling away over the same reach. */
final class DoorWarp {
	private DoorWarp() {
	}

	/** The strongest pull of these running doorways at a spot. */
	static double at(List<Vec3> open, double x, double z) {
		double best = 0;
		for (Vec3 door : open) {
			best = Math.max(best, Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, Math.hypot(x - door.x, z - door.z)));
		}
		return best;
	}
}
