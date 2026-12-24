package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.civilcraft.world.warp.Warp;
import java.util.List;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

/** A running doorway pulls at the ground like an open tunnel and the strongest one nearby is what a spot reads. */
class DoorWarpTest {
	@Test
	void fullAtTheRingAndNothingPastItsReach() {
		List<Vec3> open = List.of(new Vec3(100, 70, 100));
		assertEquals(Warp.TUNNEL_PEAK, DoorWarp.at(open, 100, 100), 1e-9);
		assertEquals(Warp.TUNNEL_PEAK / 2, DoorWarp.at(open, 100 + Warp.TUNNEL_REACH / 2, 100), 1e-9);
		assertEquals(0, DoorWarp.at(open, 100 + Warp.TUNNEL_REACH, 100), 1e-9);
	}

	@Test
	void theStrongestDoorwayCountsAndAClosedOneIsNotThere() {
		List<Vec3> open = List.of(new Vec3(0, 0, 0), new Vec3(40, 0, 0));
		assertEquals(Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, 10), DoorWarp.at(open, 30, 0), 1e-9);
		assertEquals(0, DoorWarp.at(List.of(), 0, 0), 1e-9);
	}
}
