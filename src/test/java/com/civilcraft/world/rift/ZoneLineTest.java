package com.civilcraft.world.rift;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.core.hud.ResearchLines;
import org.junit.jupiter.api.Test;

class ZoneLineTest {
	/** The line used to be cut off before the number it is there for. */
	@Test
	void theWarpLineFitsTheSidebar() {
		for (int warp : new int[] {1, 37, 100}) {
			assertTrue(ResearchLines.visible(Rifts.zoneLine(warp)) <= ResearchLines.MAX_WIDTH, Rifts.zoneLine(warp));
		}
	}

	@Test
	void theLineReadsWarpAndThePercent() {
		assertEquals("&7Warp &f37%", Rifts.zoneLine(37));
	}
}
