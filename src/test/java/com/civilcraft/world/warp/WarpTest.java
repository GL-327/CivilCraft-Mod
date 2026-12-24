package com.civilcraft.world.warp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class WarpTest {
	private static final double EPS = 1e-9;

	@Test
	void aSourceIsFullAtItsCentreAndGoneAtItsReach() {
		assertEquals(100, Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, 0), EPS);
		assertEquals(50, Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, Warp.TUNNEL_REACH / 2), EPS);
		assertEquals(0, Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, Warp.TUNNEL_REACH), EPS);
		assertEquals(0, Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, 1_000), EPS);
		assertEquals(100, Warp.falloff(Warp.TUNNEL_PEAK, Warp.TUNNEL_REACH, -3), EPS);
	}

	@Test
	void falloffNeverRisesWithDistance() {
		double last = Double.MAX_VALUE;
		for (double distance = 0; distance < 200; distance += 2) {
			double now = Warp.falloff(Warp.RIFT_PEAK, Warp.RIFT_REACH, distance);
			assertTrue(now <= last);
			last = now;
		}
	}

	@Test
	void sourcesRankTunnelThenRiftThenEndPortalThenNetherPortal() {
		assertTrue(Warp.TUNNEL_PEAK > Warp.RIFT_PEAK);
		assertTrue(Warp.RIFT_PEAK > Warp.END_PORTAL_PEAK);
		assertTrue(Warp.END_PORTAL_PEAK > Warp.NETHER_PORTAL_PEAK);
		assertEquals(15, Warp.NETHER_PORTAL_PEAK, EPS);
		assertEquals(32, Warp.NETHER_PORTAL_REACH, EPS);
		assertEquals(25, Warp.END_PORTAL_PEAK, EPS);
		assertEquals(48, Warp.END_PORTAL_REACH, EPS);
		assertEquals(160, Warp.TUNNEL_REACH, EPS);
	}

	@Test
	void sourcesTakeTheHighestAndNeverAdd() {
		assertEquals(40, Warp.strongest(10, 40, 25), EPS);
		assertEquals(0, Warp.strongest(), EPS);
		assertEquals(100, Warp.strongest(100, 100, 100), EPS);
		assertEquals(100, Warp.strongest(180, 20), EPS);
	}

	@Test
	void aCopyHasOneWarpFromHowDeepItIs() {
		assertEquals(Warp.COPY_SHALLOWEST, Warp.copyWarp(0), EPS);
		assertEquals(100, Warp.copyWarp(1), EPS);
		assertEquals(70, Warp.copyWarp(0.5), EPS);
		assertEquals(100, Warp.copyWarp(4), EPS);
		assertEquals(Warp.COPY_SHALLOWEST, Warp.copyWarp(-1), EPS);
		double last = 0;
		for (double depth = 0; depth <= 1; depth += 0.05) {
			assertTrue(Warp.copyWarp(depth) >= last);
			last = Warp.copyWarp(depth);
		}
	}
}
