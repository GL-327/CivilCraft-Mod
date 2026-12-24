package com.civilcraft.world.copies.kinds;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.piece.Pyramid;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

class PlumbLineTest {
	/** Somebody who stands on the field with the bob over them has to be able to go on standing there. */
	@Test
	void theBobNeverComesDownToTheFieldAndNeverLeavesItsLine() {
		for (int time = 0; time < PlumbLine.ROUND * 2; time += 7) {
			Vec3 at = PlumbLine.swing(time, 1);
			assertTrue(at.y >= 0 && at.y < 100, "at " + time + " it hangs " + at.y + " over its lowest");
			assertEquals(PlumbLine.LONG, at.subtract(0, PlumbLine.LONG, 0).length(), 0.01, "the line is as long as ever at " + time);
			assertTrue(Math.max(Math.abs(at.x), Math.abs(at.z)) < Pyramid.FIELD, "it stays over the field at " + time);
			assertTrue(PlumbLine.lean(time, 1).length() <= 1.0001, "nothing leans more than it can at " + time);
		}
	}

	@Test
	void itIsSlowEnoughToWalkAwayFrom() {
		double most = 0;
		for (int time = 0; time < PlumbLine.PERIOD * 4; time++) {
			most = Math.max(most, PlumbLine.swing(time + 1, 1).subtract(PlumbLine.swing(time, 1)).length());
		}
		assertTrue(most < 1.3, "it goes " + most + " blocks a tick at its fastest");
	}

	/** Within a minute anybody has been pushed one way and had a rest from it, and the river has been up a bank. */
	@Test
	void everybodyFeelsItWithinAMinute() {
		for (int start = 0; start < PlumbLine.ROUND; start += 997) {
			boolean pushed = false, still = false, river = false;
			for (int time = start; time < start + 1200; time++) {
				Vec3 lean = PlumbLine.lean(time, 1);
				pushed |= PlumbLine.pushed(lean.length()) > 0.6;
				still |= PlumbLine.pushed(lean.length()) == 0;
				river |= Math.abs(lean.z) > 0.27;
			}
			assertTrue(pushed && still && river, "from " + start + ": pushed " + pushed + ", let be " + still + ", river " + river);
		}
	}

	@Test
	void atRestDownIsDown() {
		assertEquals(0, PlumbLine.lean(1234, 0).length(), 1.0E-9);
		assertEquals(0, PlumbLine.swing(1234, 0).length(), 1.0E-9);
	}
}
